"""Collectors: central syslog, NetFlow v5 (softflowd), interface counters, ping probes.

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
COUNTER_CMD = ("for i in /sys/class/net/eth*; do echo ${i##*/} $(cat $i/operstate); done; "
               "echo ==; cat /proc/net/dev; echo ==; tc -s -j qdisc show")


class Collectors:
    def __init__(self, topo, sc, run_dir, log):
        self.topo, self.sc, self.log = topo, sc, log
        self.out = {k: Jsonl(f"{run_dir}/telemetry/{k}.jsonl")
                    for k in ("counters", "flows", "syslog", "probes")}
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
            if f["type"] == "telemetry_silence":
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

    # --- exporters and pollers: start once the lab is up ---------------------
    def start_exporters(self):
        """One softflowd per router interface, ingress direction only, so a
        flow is reported once per hop with its ingress interface."""
        f = self.sc["flows"]
        tmo = " ".join(f"-t {k}={v}" for k, v in (
            ("maxlife", f["active_timeout_s"]), ("expint", 5), ("tcp", f["idle_timeout_s"]),
            ("udp", f["idle_timeout_s"]), ("icmp", f["idle_timeout_s"]),
            ("general", f["idle_timeout_s"]), ("tcp.fin", 5), ("tcp.rst", 5)))
        dest = f"{self.topo['mgmt']['gateway']}:{NETFLOW_PORT}"
        for name, n in self.topo["nodes"].items():
            if n["role"] == "host":
                continue
            dexec(self.topo, name, " && ".join(
                f"softflowd -i {ifn[3:]}:{ifn} -n {dest} -v 5 -s {f['sampling']} {tmo} "
                f"-p /run/softflowd.{ifn}.pid -c /run/softflowd.{ifn}.ctl inbound"
                for ifn in n["interfaces"]))

    def stop_exporters(self):
        """SIGTERM makes softflowd export its remaining flows and exit
        (softflowctl shutdown can block on an idle interface)."""
        for name, n in self.topo["nodes"].items():
            if n["role"] != "host":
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
        p = dexec(self.topo, name, COUNTER_CMD, check=False, timeout=10)
        ts = (t0 + time.time()) / 2
        if p.returncode != 0:
            return
        oper_s, dev_s, tc_s = p.stdout.split("==\n")
        oper = dict(l.split() for l in oper_s.splitlines() if l.strip())
        qd = {q["dev"]: q for q in json.loads(tc_s or "[]") if q.get("root")}
        for line in dev_s.splitlines()[2:]:
            ifn, vals = line.split(":")
            ifn, v = ifn.strip(), [int(x) for x in vals.split()]
            if ifn not in self.topo["nodes"][name]["interfaces"]:
                continue   # skip lo and the management interface
            q = qd.get(ifn, {})
            rec = {
                "ts": round(ts, 3), "node": name, "if": ifn,
                "oper": "up" if oper.get(ifn) == "up" else "down",
                "rx_bytes": v[0], "rx_packets": v[1], "rx_errors": v[2], "rx_dropped": v[3],
                "tx_bytes": v[8], "tx_packets": v[9], "tx_errors": v[10], "tx_dropped": v[11],
                "tx_discards": q.get("drops", 0), "tx_backlog_bytes": q.get("backlog", 0)}
            self.last[(name, ifn)] = rec
            if name in self.frozen:          # stale values, fresh timestamp
                rec = dict(self.freeze_at.get((name, ifn), rec), ts=rec["ts"])
            self._emit("counters", name, rec)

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
            self.log(f"counter poll {name}: {e!r}")

    def _probe(self, src, targets):
        p = self.sc["probes"]
        cmd = SUDO + ["docker", "exec", container(self.topo, src), "fping", "-D", "-l",
                      "-p", str(p["interval_ms"]), "-t", str(p["timeout_ms"])] + targets
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.procs.append((src, proc))
        for line in proc.stdout:
            m = FPING_RE.match(line)
            if m:
                rtt = float(m.group(4)) if m.group(4) else None
                self._emit("probes", src, {
                    "ts": float(m.group(1)), "src": src,
                    "dst": self.addr_owner.get(m.group(2), m.group(2)), "dst_ip": m.group(2),
                    "seq": int(m.group(3)), "ok": rtt is not None, "rtt_ms": rtt})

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
