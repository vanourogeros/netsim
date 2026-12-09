"""Collectors: central syslog, NetFlow v5 (softflowd), interface counters,
device metrics (HA, routing, daemons, tunnel and line monitors), ping probes.

Receivers bind to the lab management bridge address only (never a public one).
All streams are written in the shared schema (netsim/schema.py).
"""
import json
import re
import socket
import struct
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from .topo import NETFLOW_PORT, SYSLOG_PORT
from .util import SUDO, Jsonl, container, dexec

SYSLOG_RE = re.compile(r"<(\d+)>(?:\w{3}\s+\d+\s[\d:]+\s)?([^\s\[:]+)(?:\[(\d+)\])?:\s?(.*)", re.S)
FPING_RE = re.compile(r"\[(\d+\.\d+)\] (\S+)\s+: \[(\d+)\], (?:\d+ bytes, ([\d.]+) ms|timed out)")
NF5_HDR = struct.Struct("!HHIIIIBBH")
NF5_REC = struct.Struct("!4s4s4sHHIIIIHHBBBBHHBBH")
FPING_C_RE = re.compile(r"^(\S+)\s+:\s+(.*)$")


class Collectors:
    def __init__(self, topo, sc, run_dir, log):
        self.topo, self.sc, self.log = topo, sc, log
        self.out = {k: Jsonl(f"{run_dir}/telemetry/{k}.jsonl")
                    for k in ("counters", "flows", "syslog", "probes", "metrics")}
        self.by_ip = {n["mgmt_ip"]: name for name, n in topo["nodes"].items()}
        self.addr_owner = {}
        for name, n in topo["nodes"].items():
            for key in ("loopback", "ip"):
                if key in n:
                    self.addr_owner[n[key]] = name
        self.stop = threading.Event()
        self.silent = set()          # (node, stream) muted by telemetry faults
        self.frozen = set()          # nodes whose counters are frozen
        self.freeze_at = {}          # (node, if) -> counter record at freeze time
        self.last = {}               # (node, if) -> last real counter record
        self.threads, self.procs, self.socks = [], [], []

    def set_masks(self, faults):
        """Recompute telemetry masks from the active telemetry faults."""
        silent, frozen = set(), set()
        for f in faults:
            node = f["target"].split(":")[0]
            if f["type"] == "node_down":
                silent |= {(node, s) for s in self.out}
            elif f["type"] == "telemetry_silence":
                silent |= {(node, s) for s in f.get("params", {}).get("streams", self.out)}
            elif f["type"] == "counters_freeze":
                frozen.add(node)
        self.freeze_at = {k: v for k, v in self.freeze_at.items() if k[0] in frozen}
        for k, rec in self.last.items():
            if k[0] in frozen and k not in self.freeze_at:
                self.freeze_at[k] = rec
        self.silent, self.frozen = silent, frozen

    def _emit(self, kind, node, rec):
        if (node, kind) not in self.silent:
            self.out[kind].write(rec)

    def _spawn(self, fn, *a):
        t = threading.Thread(target=self._guard, args=(fn, *a), daemon=True)
        t.start()
        self.threads.append(t)

    def _guard(self, fn, *a):
        try:
            fn(*a)
        except Exception as e:  # a dead collector must be visible, not silent
            if not self.stop.is_set():
                self.log(f"collector {fn.__name__} died: {e!r}")

    def _udp(self, port):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
        s.bind((self.topo["mgmt"]["gateway"], port))
        s.settimeout(0.5)
        self.socks.append(s)
        return s

    def _recv(self, sock, handle):
        while not self.stop.is_set():
            try:
                data, (ip, _) = sock.recvfrom(65535)
            except socket.timeout:
                continue
            except OSError:
                return
            node = self.by_ip.get(ip)
            if node:
                handle(time.time(), node, data)

    # --- receivers: start before the lab is deployed -------------------------
    def start_receivers(self):
        self._spawn(self._recv, self._udp(SYSLOG_PORT), self._syslog)
        self._spawn(self._recv, self._udp(NETFLOW_PORT), self._netflow)

    def _syslog(self, ts, node, data):
        m = SYSLOG_RE.match(data.decode("utf-8", "replace").rstrip("\n\x00"))
        if not m:
            return
        pri = int(m.group(1))
        self._emit("syslog", node, {
            "ts": round(ts, 6), "node": node, "facility": pri >> 3, "severity": pri & 7,
            "program": m.group(2), "pid": int(m.group(3)) if m.group(3) else None,
            "msg": m.group(4)})

    def _netflow(self, ts, node, data):
        if len(data) < NF5_HDR.size:
            return
        ver, count, uptime, secs, nsecs, *_ = NF5_HDR.unpack_from(data)
        if ver != 5:
            return
        boot = secs + nsecs / 1e9 - uptime / 1e3   # exporter epoch at sysuptime 0
        ifs = self.topo["nodes"][node]["interfaces"]
        for i in range(count):
            off = NF5_HDR.size + i * NF5_REC.size
            if off + NF5_REC.size > len(data):
                break
            (src, dst, _nh, in_if, _out, pkts, octets, first, last, sport, dport,
             _p, flags, proto, tos, *_) = NF5_REC.unpack_from(data, off)
            ifname = f"eth{in_if}"
            if ifname not in ifs:
                continue
            self._emit("flows", node, {
                "ts": round(ts, 6), "node": node, "in_if": ifname,
                "src": socket.inet_ntoa(src), "dst": socket.inet_ntoa(dst),
                "sport": sport, "dport": dport, "proto": proto,
                "tos": tos, "tcp_flags": flags, "packets": pkts, "bytes": octets,
                "t_first": round(boot + first / 1e3, 3), "t_last": round(boot + last / 1e3, 3),
                "sampling": self.sc["flows"]["sampling"]})

    # --- pollers: start once the lab is up ---------------------------------
    def stop_exporters(self):
        """SIGTERM makes softflowd export its remaining flows and exit
        (softflowctl shutdown can block on an idle interface)."""
        for name, n in self.topo["nodes"].items():
            if n.get("exports_flows"):
                dexec(self.topo, name, "pkill -TERM softflowd", check=False, timeout=15)

    def start_pollers(self):
        self._spawn(self._counters)
        hosts = {k: n for k, n in self.topo["nodes"].items() if n["role"] == "host"}
        kinds = self.sc["probes"]["targets"]
        for src in hosts:
            targets = []
            if "hosts" in kinds:
                targets += [n["ip"] for k, n in hosts.items() if k != src]
            if "loopbacks" in kinds:
                targets += [n["loopback"] for n in self.topo["nodes"].values() if "loopback" in n]
            self._spawn(self._probe, src, targets)

    def _poll_one(self, name):
        t0 = time.time()
        p = dexec(self.topo, name, "netsim-poll", check=False, timeout=15)
        ts = round((t0 + time.time()) / 2, 3)
        if p.returncode != 0:
            return
        sec, cur = {}, None
        for line in p.stdout.splitlines():
            if line.startswith("##"):
                cur = line[2:].strip()
                sec[cur] = []
            elif cur:
                sec[cur].append(line)
        self._emit_counters(name, ts, sec)
        if "daemons" in sec:
            self._emit_metrics(name, ts, sec)

    def _emit_counters(self, name, ts, sec):
        ifs = self.topo["nodes"][name]["interfaces"]
        oper = {l.split()[0]: l.split()[1] for l in sec.get("oper", []) if len(l.split()) >= 2}
        try:
            qd = {q["dev"]: q for q in json.loads("\n".join(sec.get("tc", [])) or "[]") if q.get("root")}
        except ValueError:
            qd = {}
        for line in sec.get("dev", [])[2:]:
            ifn, vals = line.split(":", 1)
            ifn, v = ifn.strip(), [int(x) for x in vals.split()]
            if ifn not in ifs:
                continue   # lo, the management interface, bridges
            q = qd.get(ifn, {})
            rec = {
                "ts": ts, "node": name, "if": ifn,
                # GRE devices report "unknown" while working
                "oper": "up" if oper.get(ifn) in ("up", "unknown") else "down",
                "rx_bytes": v[0], "rx_packets": v[1], "rx_errors": v[2], "rx_dropped": v[3],
                "tx_bytes": v[8], "tx_packets": v[9], "tx_errors": v[10], "tx_dropped": v[11],
                "tx_discards": q.get("drops", 0), "tx_backlog_bytes": q.get("backlog", 0)}
            self.last[(name, ifn)] = rec
            if name in self.frozen:          # stale values, fresh timestamp
                rec = dict(self.freeze_at.get((name, ifn), rec), ts=ts)
            self._emit("counters", name, rec)

    def _emit_metrics(self, name, ts, sec):
        n = self.topo["nodes"][name]

        def m(metric, value, **labels):
            self._emit("metrics", name, {"ts": ts, "node": name, "name": metric,
                                         "labels": {k: str(v) for k, v in labels.items()},
                                         "value": float(value)})

        def js(key):
            try:
                return json.loads("\n".join(sec.get(key, [])) or "{}")
            except ValueError:
                return None
        for line in sec["daemons"]:
            d, up = line.split()
            m("daemon_up", int(up), daemon=d)
        if n.get("cluster_prio") is not None or "ha" in sec and sec["ha"]:
            st = (sec.get("ha") or ["unknown"])[0].strip() or "unknown"
            m("ha_state", 1, state=st)
        ospf = js("ospf")
        if ospf is not None and "ospfd" in [l.split()[0] for l in sec["daemons"]]:
            nbrs = ospf.get("neighbors", {})
            for rid, lst in nbrs.items():
                for x in lst if isinstance(lst, list) else [lst]:
                    st = str(x.get("nbrState", x.get("state", "?"))).split("/")[0]
                    iface = str(x.get("ifaceName", "")).split(":")[0]
                    m("ospf_neighbor", 1, neighbor_id=rid, iface=iface, state=st,
                      peer_host=self._tunnel_peer(name, iface))
            m("ospf_neighbors_total", sum(len(v) if isinstance(v, list) else 1 for v in nbrs.values()))
        def walk(x):
            if isinstance(x, dict):
                yield x
                for v in x.values():
                    yield from walk(v)
            elif isinstance(x, list):
                for v in x:
                    yield from walk(v)
        if "isis" in sec:
            adj = [d for d in walk(js("isis") or {}) if "adj" in d]
            for d in adj:
                i = d.get("interface")
                ifn, st = (i.get("name", ""), i.get("state", "")) if isinstance(i, dict) else (i or "", d.get("state", ""))
                m("isis_adjacency", str(st).lower() == "up", neighbor=d["adj"], iface=ifn, state=st)
            m("isis_adjacencies_total", len(adj))
        if "ldp" in sec:
            nb = [d for d in walk(js("ldp") or {}) if "neighborId" in d]
            for d in nb:
                m("ldp_session_up", str(d.get("state", "")).upper() == "OPERATIONAL",
                  neighbor=d["neighborId"], state=d.get("state", ""))
            m("ldp_sessions_total", len(nb))
        bgp = js("bgp")
        if bgp:
            for peer, x in bgp.get("peers", {}).items():
                m("bgp_peer_up", x.get("state") == "Established", peer=peer,
                  peer_host=x.get("desc", x.get("hostname", "")))
        routes = js("routes")
        if routes:
            for r in routes.get("routes", []):
                m("route_total", r.get("rib", 0), proto=r.get("type"), table="rib")
                m("route_total", r.get("fib", 0), proto=r.get("type"), table="fib")
        for line in sec.get("kfib", []):
            c, proto = line.split()
            m("kernel_route_total", int(c), proto=proto)
        tun = {i["peer_ip"]: (ifn, i) for ifn, i in n["interfaces"].items() if i["kind"] == "tunnel"}
        for target, samples in self._fping_c(sec.get("tunnels", [])):
            if target not in tun:
                continue
            ifn, i = tun[target]
            loss, rtt = samples
            status = 3 if loss == 100 else 1 if loss > 20 else 0      # tmon: 0 up, 1 slow, 3 down
            kw = dict(tunnel=i["tunnel_id"], iface=ifn, remote_host=i["peer"], partition=i["partition"])
            m("tunnel_status", status, **kw)
            m("tunnel_loss_pct", loss, **kw)
            if rtt is not None:
                m("tunnel_rtt_ms", rtt, **kw)
        cur = None
        lines = {ln["if"]: ln for ln in n.get("lines", [])}
        for line in sec.get("lines", []):
            if line.startswith("@ "):
                cur = lines.get(line[2:].strip())
                continue
            for target, (loss, rtt) in self._fping_c([line]):
                if cur:
                    kw = dict(line_id=cur["line_id"], iface=cur["if"], target=target)
                    m("line_probe_up", loss < 100, **kw)
                    if rtt is not None:
                        m("line_probe_rtt_ms", rtt, **kw)

    def _tunnel_peer(self, name, iface):
        i = self.topo["nodes"][name]["interfaces"].get(iface)
        return i["peer"] if i else ""

    @staticmethod
    def _fping_c(lines):
        """Parse `fping -C N -q` lines: 'addr : 0.10 - 0.12' -> (addr, (loss%, mean rtt))."""
        for line in lines:
            mm = FPING_C_RE.match(line.strip())
            if not mm:
                continue
            vals = mm.group(2).split()
            ok = [float(v) for v in vals if v != "-"]
            if vals:
                yield mm.group(1), (round(100 * (len(vals) - len(ok)) / len(vals), 1),
                                    round(sum(ok) / len(ok), 3) if ok else None)

    def _counters(self):
        interval = self.sc["counters"]["interval_s"]
        nxt = time.time()
        with ThreadPoolExecutor(len(self.topo["nodes"])) as pool:
            while not self.stop.is_set():
                list(pool.map(self._safe_poll, self.topo["nodes"]))
                nxt += interval
                self.stop.wait(max(0, nxt - time.time()))

    def _safe_poll(self, name):
        try:
            self._poll_one(name)
        except Exception as e:
            self.log(f"poll {name}: {e!r}")

    def _probe(self, src, targets):
        """fping in loop mode from a host; restarted if it dies (e.g. node power cycle)."""
        p = self.sc["probes"]
        cmd = SUDO + ["docker", "exec", container(self.topo, src), "fping", "-D", "-l",
                      "-p", str(p["interval_ms"]), "-t", str(p["timeout_ms"])] + targets
        while not self.stop.is_set():
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            self.procs.append((src, proc))
            for line in proc.stdout:
                mm = FPING_RE.match(line)
                if mm:
                    rtt = float(mm.group(4)) if mm.group(4) else None
                    self._emit("probes", src, {
                        "ts": float(mm.group(1)), "src": src,
                        "dst": self.addr_owner.get(mm.group(2), mm.group(2)), "dst_ip": mm.group(2),
                        "seq": int(mm.group(3)), "ok": rtt is not None, "rtt_ms": rtt})
            proc.wait()
            self.stop.wait(2)

    def shutdown(self):
        for src, _ in self.procs:
            try:
                dexec(self.topo, src, "pkill fping", check=False, timeout=15)
            except Exception as e:
                self.log(f"stop probes {src}: {e!r}")
        try:
            self.stop_exporters()
        except Exception as e:
            self.log(f"stop exporters: {e!r}")
        time.sleep(1.5)          # let the last NetFlow datagrams arrive
        self.stop.set()
        for t in self.threads:
            t.join(timeout=5)
        for s in self.socks:
            s.close()
        for w in self.out.values():
            w.close()
        return {k: w.n for k, w in self.out.items()}
