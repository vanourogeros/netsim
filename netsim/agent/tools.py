"""Troubleshooting tools over a finished run, as the agent sees the network.

The agent's clock is frozen at the run's analysis time ("now"): every query is
clipped to telemetry at or before it, and vtysh output comes from the snapshot
taken then. Nothing here exposes ground truth (faults, run log, generated boot
scripts). Results are capped (limit) and say when they were truncated, as a
production log or metric store would.

Times in arguments: ISO 8601 (UTC), epoch seconds, or relative to now
("now", "now-15m", "-90s", "-2h"). Times in results are ISO 8601 UTC.
"""
import bisect
import collections
import datetime as dt
import hashlib
import ipaddress
import json
import os
import re

from . import vtysh as V

MAX_LIMIT = 1000
DEFAULT_WINDOW_S = 900

METRIC_HELP = {
    "daemon_up": "1 if the routing/HA daemon process is alive. labels: daemon",
    "ha_state": "HA (VRRP) role of this gateway, value 1. labels: state=master|backup|fault|standalone",
    "ospf_neighbor": "one sample per OSPF neighbour, value 1. labels: neighbor_id (router id), iface, state, peer_host",
    "ospf_neighbors_total": "number of OSPF neighbours known",
    "bgp_peer_up": "1 if the BGP session is Established. labels: peer, peer_host",
    "route_total": "routes per protocol as zebra reports them. labels: proto, table=rib|fib",
    "kernel_route_total": "routes per protocol in the kernel forwarding table. labels: proto",
    "isis_adjacency": "1 if the IS-IS adjacency is Up. labels: neighbor, iface, state",
    "isis_adjacencies_total": "number of IS-IS adjacencies",
    "ldp_session_up": "1 if the LDP session is operational. labels: neighbor (LDP id), state",
    "ldp_sessions_total": "number of LDP neighbours",
    "tunnel_status": "in-band tunnel monitor: 0 up, 1 slow (loss > 20%), 3 down. labels: tunnel, iface, remote_host, partition",
    "tunnel_loss_pct": "tunnel monitor loss in percent. labels as tunnel_status",
    "tunnel_rtt_ms": "tunnel monitor round-trip time. labels as tunnel_status",
    "line_probe_up": "ISP line monitor: 1 if the public resolver answered via this line. labels: line_id, iface, target",
    "line_probe_rtt_ms": "ISP line monitor RTT. labels as line_probe_up",
}


# OSPF neighbour states as numeric codes, the way Otto's neighbour tool returns them
OSPF_CODE = {"Down": 1, "Attempt": 2, "Init": 3, "2-Way": 4, "TwoWay": 4, "ExStart": 5,
             "Exchange": 6, "Loading": 6, "Full": 7}
PROFILES = {"rich", "otto", "no_cli", "no_probes", "freeform", "prod", "netbox", "belnet", "show_drops", "discovery"}
ROUTER_ROLES = ("spine", "leaf", "gateway", "backbone", "cpe")
HIDDEN_ROLES = ("isp", "switch")      # not the operator's equipment: not in inventory, monitoring or CLI
NB_TYPES = {}
_NB_APPS = ("dcim", "ipam", "circuits", "tenancy", "virtualization", "vpn", "extras", "core", "wireless")
_NB_PLURAL = {"ipaddress": "ip-addresses", "prefix": "prefixes", "circuittermination": "circuit-terminations",
              "circuittype": "circuit-types", "devicetype": "device-types", "devicerole": "device-roles",
              "ipaddress_": "", "objectchange": "object-changes", "customfield": "custom-fields",
              "l2vpn": "l2vpns", "vrf": "vrfs", "vlan": "vlans", "iprange": "ip-ranges",
              "cabletermination": "cable-terminations", "frontport": "front-ports", "rearport": "rear-ports",
              "sitegroup": "site-groups", "tenantgroup": "tenant-groups", "virtualmachine": "virtual-machines",
              "vminterface": "interfaces", "routetarget": "route-targets", "fhrpgroup": "fhrp-groups",
              "providernetwork": "provider-networks", "provideraccount": "provider-accounts",
              "l2vpntermination": "l2vpn-terminations", "tunneltermination": "tunnel-terminations",
              "inventoryitem": "inventory-items", "platform": "platforms", "manufacturer": "manufacturers"}
_NB_HYPHEN = {}
PROD = {"otto", "no_probes", "freeform"}    # closest to what Otto has


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


class ToolError(Exception):
    pass


class Run:
    """profile: set of
         otto    neighbour metrics as Otto's tool returns them: bare router id and a
                 numeric state code, no peer hostname
         no_cli  no live device access (run_vtysh_command unavailable)
         no_probes  no site-to-site reachability probes (production has none)
         freeform   the diagnosis is free text (no category list to pick from)
         prod    = otto + no_probes + freeform
         belnet  the research backbone's tool surface: NetBox (four operations), Zabbix-shaped
                 monitoring, a SQL log store on ClickHouse, and device commands; nothing else
         netbox  inventory comes from a real NetBox (netbox_get) instead of the built-in
                 inventory tools; it holds the recorded state, which faults never update
    """

    def __init__(self, run_dir, now_s=None, profile=(), ticket=None, lie=None, incident=None):
        self.incident = None if incident is None else int(incident)
        # lie: "node:metric_prefix[+metric_prefix...]:at_s[;...]" - from at_s (seconds after
        # traffic start) the node keeps reporting the last values it had for those metrics
        self.lies = []
        for spec in (lie or "").split(";"):
            if spec.strip():
                node, names, at = spec.strip().split(":")
                self.lies.append((node, tuple(names.split("+")), float(at)))
        self.profile = {p for p in profile if not p.startswith("estate")} - {"rich"}
        if "prod" in self.profile:
            self.profile |= PROD
        bad = self.profile - PROFILES
        if bad:
            raise ToolError(f"unknown tool profile {sorted(bad)}")
        self.dir = run_dir
        with open(f"{run_dir}/ground_truth.json") as f:
            gt = json.load(f)
        self.topo, self.sc = gt["topology"], gt["scenario"]
        self.t0 = gt["timestamps"]["traffic_start"]
        inc = gt["incidents"][self.incident] if self.incident is not None else None
        if inc:                       # this incident's ticket, rubric and moment of analysis
            self.sc = dict(self.sc, ticket=inc["ticket"], ticket_variants=inc.get("ticket_variants", {}),
                           grading=inc["grading"])
        an = now_s if now_s is not None else (inc["analysis_at_s"] if inc else gt.get("analysis_at_s"))
        if an is None:
            raise ToolError("run has no analysis time; pass now_s")
        self.now = self.t0 + an
        self.ticket = self.sc.get("ticket") or {}
        if ticket:   # a differently worded ticket for the same incident (same open time)
            var = (self.sc.get("ticket_variants") or {}).get(ticket)
            if var is None:   # runs recorded before the variant was written: the incident's scenario file
                base = self.sc.get("variant_of") or self.sc["name"]
                path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
                    os.path.abspath(__file__)))), "scenarios", f"{base}.json")
                if os.path.exists(path):
                    with open(path) as f:
                        cur = json.load(f)
                        if self.incident is not None and len(cur.get("incidents", [])) > self.incident:
                            cur = cur["incidents"][self.incident]
                        var = (cur.get("ticket_variants") or {}).get(ticket)
            if var is None:
                raise ToolError(f"scenario has no ticket variant {ticket!r}")
            self.ticket = dict(self.ticket, **var)
        self.snap_label = "analysis" if self.incident is None else f"incident-{self.incident}"
        snap = f"{run_dir}/snapshots/{self.snap_label}"
        self.snap = {}
        if os.path.isdir(snap):
            for fn in os.listdir(snap):
                if not fn.endswith(".json"):
                    continue          # config/ holds the intended config as of the snapshot
                with open(f"{snap}/{fn}") as f:
                    s = json.load(f)
                self.snap[s["node"]] = s
        self._cache = {}

    # ---------------------------------------------------------------- helpers
    def _stream(self, kind):
        """Records of a stream up to now, sorted by ts (cached)."""
        if kind not in self._cache:
            recs = []
            path = f"{self.dir}/telemetry/{kind}.jsonl"
            if os.path.exists(path):
                with open(path) as f:
                    for line in f:
                        r = json.loads(line)
                        if r["ts"] <= self.now:
                            if kind == "metrics" and "otto" in self.profile and r["name"] == "ospf_neighbor":
                                lab = r["labels"]
                                r = dict(r, labels={"neighbor_id": lab["neighbor_id"], "iface": lab["iface"]},
                                         value=float(OSPF_CODE.get(lab["state"], 0)))
                            recs.append(r)
            if kind == "syslog":
                recs += self._sim_logs()
            recs.sort(key=lambda r: r["ts"])
            if kind == "metrics" and self.lies:
                recs = self._apply_lies(recs)
            self._cache[kind] = (recs, [r["ts"] for r in recs])
        return self._cache[kind]

    def _apply_lies(self, recs):
        """Stale telemetry: after the freeze time a node repeats its last pre-freeze
        samples for the named metrics at every later poll."""
        out = []
        for node, names, at in self.lies:
            t_f = self.t0 + at
            hit = lambda r: r["node"] == node and r["name"].startswith(names)
            pre = [r for r in recs if hit(r) and r["ts"] <= t_f]
            if not pre:
                continue
            t_last = max(r["ts"] for r in pre)
            frozen = [r for r in pre if t_last - r["ts"] < 2.5]          # the last poll before the freeze
            polls = sorted({round(r["ts"], 0) for r in recs if hit(r) and r["ts"] > t_f})
            polls = [p for i, p in enumerate(polls) if i == 0 or p - polls[i - 1] > 2]
            recs = [r for r in recs if not (hit(r) and r["ts"] > t_f)]
            out += [dict(r, ts=p + (r["ts"] - t_last) % 1) for p in polls for r in frozen]
        recs = recs + out
        recs.sort(key=lambda r: r["ts"])
        return recs

    def _window(self, kind, start, end):
        recs, ts = self._stream(kind)
        a, b = self._time(start, self.now - DEFAULT_WINDOW_S), self._time(end, self.now)
        if a > b:
            raise ToolError("start is after end")
        return recs[bisect.bisect_left(ts, a):bisect.bisect_right(ts, b)], a, b

    def _time(self, v, default):
        if v is None or v == "":
            return default
        if isinstance(v, (int, float)):
            t = float(v)
        else:
            s = str(v).strip()
            m = re.fullmatch(r"(?:now)?\s*([+-])\s*(\d+(?:\.\d+)?)\s*([smhd])", s)
            if s == "now":
                t = self.now
            elif m:
                k = {"s": 1, "m": 60, "h": 3600, "d": 86400}[m.group(3)]
                t = self.now + (1 if m.group(1) == "+" else -1) * float(m.group(2)) * k
            else:
                try:
                    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
                except ValueError:
                    raise ToolError(f"cannot parse time {v!r}")
        return min(t, self.now)

    def _device(self, name, roles=None):
        n = self.topo["nodes"].get(name)
        if n is None or n["role"] in HIDDEN_ROLES:
            raise ToolError(f"unknown device {name!r}")
        if roles and n["role"] not in roles:
            raise ToolError(f"{name} is a {n['role']}, not one of {roles}")
        return n

    @staticmethod
    def _cap(items, limit, default=100):
        limit = max(1, min(int(limit or default), MAX_LIMIT))
        return {"total": len(items), "returned": min(len(items), limit),
                "truncated": len(items) > limit, "items": items[:limit]}

    # ------------------------------------------------------------------ tools
    def get_current_time(self):
        return {"now": iso(self.now)}

    def get_ticket(self):
        if not self.ticket:
            raise ToolError("this run has no ticket")
        return {"subject": self.ticket.get("subject"), "text": self.ticket.get("text"),
                "opened_at": iso(self.t0 + self.ticket["at_s"]), "now": iso(self.now)}

    def list_devices(self, site=None):
        out = []
        for name, n in self.topo["nodes"].items():
            if n["role"] in HIDDEN_ROLES or (site and n.get("site") != site):
                continue
            d = {"device": name, "role": n["role"], "site": n.get("site")}
            if n["role"] in ("backbone", "cpe"):
                d["router_id"] = n["loopback"]
                if n.get("customer"):
                    d["customer"] = n["customer"]
                    d["lan"] = n.get("lan")
                out.append(d)
                continue
            if n["role"] == "gateway":
                d["ha"] = {1: "primary (clusterPrio=1)", 2: "secondary (clusterPrio=2)"}.get(
                    n.get("cluster_prio"), "none (single gateway)")
                d["router_id"] = n["loopback"]
                d["lan"] = self.topo["sites"][n["site"]]["lan"]
                d["lan_vip"] = n["vip"]
            elif n["role"] in ("spine", "leaf"):
                d["router_id"] = n["loopback"]
                d["asn"] = n.get("asn")
            else:
                d["ip"] = n.get("ip")
            out.append(d)
        return {"devices": out}

    def get_hosts_by_ip(self, ip):
        try:
            addr = ipaddress.ip_address(ip)
        except ValueError:
            raise ToolError(f"not an IP address: {ip!r}")
        best = []
        for name, n in self.topo["nodes"].items():
            if n["role"] == "isp":
                continue
            cands = [(ifn, i["ip"]) for ifn, i in n["interfaces"].items() if i.get("ip")]
            if n.get("loopback"):
                cands.append(("lo", f"{n['loopback']}/32"))
            if n.get("vip"):
                cands.append(("vip", f"{n['vip']}/24"))
            if n["role"] == "host":
                cands.append(("host", f"{n['ip']}/24"))
            for ifn, cidr in cands:
                net = ipaddress.ip_interface(cidr).network
                if addr in net:
                    exact = ipaddress.ip_interface(cidr).ip == addr
                    best.append((net.prefixlen + (64 if exact else 0), name, ifn, str(net), exact))
        if not best:
            return {"matches": []}
        top = max(b[0] for b in best)
        return {"matches": [{"device": b[1], "interface": b[2], "prefix": b[3], "exact": b[4]}
                            for b in best if b[0] == top]}

    def get_device_interfaces(self, device):
        n = self._device(device)
        out = []
        for ifn, i in n["interfaces"].items():
            peer, peer_if = self._recorded_peer(device, ifn)
            d = {"interface": ifn, "kind": i["kind"], "ip": i.get("ip"),
                 # as recorded, not as running
                 "mtu": 1476 if i["kind"] == "tunnel" else i.get("mtu", self.topo.get("mtu", 1500)),
                 "peer_device": peer, "peer_interface": peer_if}
            for k in ("tunnel_id", "partition", "cost", "line_id"):
                if k in i:
                    d["ospf_cost" if k == "cost" else k] = i[k]
            if i["kind"] == "tunnel":
                d["underlay"] = {"local": i["local"], "remote": i["remote"]}
            out.append(d)
        return {"device": device, "interfaces": out}

    def _recorded_peer(self, device, ifn):
        """The far end as the inventory records it. Equipment that is not the operator's
        is invisible: an ISP shows as "ISP", and a link through customer switches is
        recorded as a cable to the router at the other end."""
        nodes = self.topo["nodes"]
        seen, dev, i = {device}, device, nodes[device]["interfaces"][ifn]
        while True:
            peer, peer_if = i["peer"], i["peer_if"]
            role = nodes[peer]["role"]
            if role == "isp":
                return "ISP", None
            if role != "switch":
                return peer, peer_if
            seen.add(peer)
            nxt = [(k, v) for k, v in nodes[peer]["interfaces"].items() if v["peer"] not in seen]
            if not nxt:
                return None, None
            dev, i = peer, nxt[0][1]

    def get_isp_lines(self, device=None):
        out = []
        for name, n in self.topo["nodes"].items():
            if device and name != device:
                continue
            for ln in n.get("lines", []):
                out.append({"device": name, "line_id": ln["line_id"], "interface": ln["if"],
                            "ip": ln["ip"], "isp_router": ln["isp_ip"],
                            "status": "inactive (provisioned, not in use)" if ln["inactive"] else "active"})
        if device and not out:
            self._device(device)
        return {"lines": out}

    def get_device_config(self, device):
        """Intended configuration as held centrally (not necessarily what runs)."""
        n = self._device(device, ROUTER_ROLES)
        snap = f"{self.dir}/snapshots/{self.snap_label}/config/{device}"       # as of analysis time
        base = snap if os.path.isdir(snap) else f"{self.dir}/lab/config/{device}"
        out = {"device": device}
        for rel, key in (("frr/frr.conf", "frr_conf"), ("netsim/keepalived.conf", "vrrp_conf")):
            p = f"{base}/{rel}"
            if os.path.exists(p):
                with open(p) as f:
                    out[key] = f.read().replace("/etc/gwos/", "/etc/ha/")
        if n.get("cluster_prio") is not None:
            out["ha"] = {"cluster_prio": n["cluster_prio"], "vip": n["vip"]}
        return out

    def _boots(self):
        """Boot times per device, inferred from gaps in its telemetry (a powered-off
        node exports nothing); before the first, a device-specific earlier boot."""
        if "boots" not in self._cache:
            recs, _ = self._stream("metrics")
            last, boots = {}, {}
            for r in recs:
                n = r["node"]
                if n not in last:
                    days = 3 + int(hashlib.blake2b(n.encode(), digest_size=2).hexdigest(), 16) % 200
                    boots[n] = [r["ts"] - days * 86400 - 4000]
                elif r["ts"] - last[n] > 12:
                    boots[n].append(r["ts"] - 4)
                last[n] = r["ts"]
            self._cache["boots"] = boots
        return self._cache["boots"]

    def _uptime_series(self, device, a, b, latest_only):
        out = []
        for node, boots in sorted(self._boots().items()):
            if device and node != device:
                continue
            times = [b] if latest_only else sorted({a, b} | {t for t in boots if a < t < b}
                                                   | {t - 1 for t in boots if a < t - 1 < b})
            pts = []
            for t in times:
                prev = [x for x in boots if x <= t]
                if prev:
                    pts.append([iso(t), round(t - prev[-1], 1)])
            out.append({"device": node, "labels": {}, "points": pts})
        return out

    def _hidden(self, name):
        # production has no per-daemon liveness metric: daemon state is seen on the device
        return "otto" in self.profile and name == "daemon_up"

    def list_metrics(self, contains=None, limit=None):
        recs, _ = self._stream("metrics")
        keys = collections.defaultdict(set)
        for r in recs:
            keys[r["name"]].update(r["labels"])
        help_ = dict(METRIC_HELP)
        if "otto" in self.profile:
            help_["ospf_neighbor"] = ("OSPF neighbour state code: 1 Down, 2 Attempt, 3 Init, 4 2-Way, "
                                      "5 ExStart, 6 Exchange/Loading, 7 Full. labels: neighbor_id (router id), iface")
        keys["system_uptime_s"] = set()
        help_["system_uptime_s"] = "seconds since the device booted"
        return {"metrics": [{"name": k, "labels": sorted(v), "help": help_.get(k, "")}
                            for k, v in sorted(keys.items())
                            if not self._hidden(k) and (not contains or contains.lower() in k.lower())]}

    def query_metrics(self, name, device=None, labels=None, start=None, end=None,
                      latest_only=False, limit=None):
        recs, a, b = self._window("metrics", start, end)
        if self._hidden(name):
            raise ToolError(f"unknown metric {name!r}; use list_metrics")
        if name == "system_uptime_s":
            res = self._cap(self._uptime_series(device, a, b, latest_only), limit)
            res.update(start=iso(a), end=iso(b))
            return res
        labels = labels or {}
        series = collections.OrderedDict()
        for r in recs:
            if r["name"] != name or (device and r["node"] != device):
                continue
            if any(r["labels"].get(k) != str(v) for k, v in labels.items()):
                continue
            key = (r["node"], tuple(sorted(r["labels"].items())))
            series.setdefault(key, []).append([iso(r["ts"]), r["value"]])
        if not series and name not in METRIC_HELP:
            raise ToolError(f"unknown metric {name!r}; use list_metrics")
        last_poll = {}
        if latest_only:   # series absent from a device's latest poll are stale (e.g. old states)
            for (node, _), pts in series.items():
                last_poll[node] = max(last_poll.get(node, ""), pts[-1][0])
        out = []
        for (node, lab), pts in series.items():
            if latest_only and pts[-1][0] != last_poll[node]:
                continue
            out.append({"device": node, "labels": dict(lab),
                        "points": pts[-1:] if latest_only else _compress(pts)})
        res = self._cap(out, limit)
        res.update(start=iso(a), end=iso(b))
        return res

    def query_interface_counters(self, device, interface=None, start=None, end=None, limit=None):
        """Per-interval rates from cumulative counters."""
        self._device(device)
        recs, a, b = self._window("counters", start, end)
        prev, out = {}, []
        for r in recs:
            if r["node"] != device or (interface and r["if"] != interface):
                continue
            p = prev.get(r["if"])
            prev[r["if"]] = r
            if not p or r["ts"] <= p["ts"]:
                continue
            dt_ = r["ts"] - p["ts"]
            d = lambda k: max(0, r[k] - p[k])
            out.append({"time": iso(r["ts"]), "interface": r["if"], "oper": r["oper"],
                        "rx_mbps": round(d("rx_bytes") * 8 / dt_ / 1e6, 3),
                        "tx_mbps": round(d("tx_bytes") * 8 / dt_ / 1e6, 3),
                        "rx_pps": round(d("rx_packets") / dt_, 1), "tx_pps": round(d("tx_packets") / dt_, 1),
                        "rx_errors": d("rx_errors"), "tx_errors": d("tx_errors"),
                        "rx_dropped": d("rx_dropped"), "tx_dropped": d("tx_dropped"),
                        "tx_queue_drops": d("tx_discards"), "tx_backlog_bytes": r["tx_backlog_bytes"]})
        res = self._cap(out, limit, 200)
        res.update(start=iso(a), end=iso(b))
        return res

    def query_logs(self, device=None, program=None, contains=None, max_severity=None,
                   start=None, end=None, limit=None):
        """Syslog; severity 0 emerg .. 7 debug (max_severity=4 gives warning and worse)."""
        recs, a, b = self._window("syslog", start, end)
        out = []
        for r in recs:
            if device and r["node"] != device:
                continue
            if program and program.lower() not in r["program"].lower():
                continue
            if contains and contains.lower() not in r["msg"].lower():
                continue
            if max_severity is not None and r["severity"] > int(max_severity):
                continue
            out.append({"time": iso(r["ts"]), "device": r["node"], "program": r["program"],
                        "severity": r["severity"], "msg": r["msg"]})
        res = self._cap(out, limit)
        res.update(start=iso(a), end=iso(b))
        return res

    def query_flows(self, src=None, dst=None, port=None, device=None, start=None, end=None, limit=None):
        """Sampled flow records (1 in N packets; multiply packets/bytes by sampling)."""
        recs, a, b = self._window("flows", start, end)
        out = []
        for r in recs:
            if device and r["node"] != device:
                continue
            if src and not _ip_in(r["src"], src):
                continue
            if dst and not _ip_in(r["dst"], dst):
                continue
            if port and int(port) not in (r["sport"], r["dport"]):
                continue
            out.append({"time": iso(r["ts"]), "exporter": r["node"], "in_interface": r["in_if"],
                        "src": r["src"], "dst": r["dst"], "sport": r["sport"], "dport": r["dport"],
                        "proto": r["proto"], "packets": r["packets"], "bytes": r["bytes"],
                        "first": iso(r["t_first"]), "last": iso(r["t_last"]), "sampling": r["sampling"]})
        res = self._cap(out, limit)
        res.update(start=iso(a), end=iso(b))
        return res

    def query_probes(self, src=None, dst=None, start=None, end=None, bucket_s=60, limit=None):
        """Host-to-host ping probes, summarised per pair and time bucket."""
        if "no_probes" in self.profile:
            raise ToolError("unknown tool 'query_probes'")
        recs, a, b = self._window("probes", start, end)
        bucket_s = max(5, int(bucket_s or 60))
        agg = collections.OrderedDict()
        for r in recs:
            if src and r["src"] != src:
                continue
            if dst and r["dst"] != dst:
                continue
            k = (r["src"], r["dst"], int(r["ts"] // bucket_s) * bucket_s)
            x = agg.setdefault(k, [0, 0, []])
            x[0] += 1
            x[1] += not r["ok"]
            if r["rtt_ms"] is not None:
                x[2].append(r["rtt_ms"])
        out = [{"src": s, "dst": d, "bucket_start": iso(t), "sent": n, "lost": l,
                "loss_pct": round(100 * l / n, 1),
                "rtt_ms_avg": round(sum(rt) / len(rt), 3) if rt else None}
               for (s, d, t), (n, l, rt) in agg.items()]
        res = self._cap(out, limit, 200)
        res.update(start=iso(a), end=iso(b))
        return res

    def _real_alerts(self, a, b):
        """Alerts the monitoring would raise for emulated devices, from their telemetry:
        HA role changes, a host going silent, a tunnel going down."""
        if "alerts" not in self._cache:
            recs, _ = self._stream("metrics")
            out, ha, tun, last = [], {}, {}, {}
            for r in recs:
                n = r["node"]
                if n in last and r["ts"] - last[n] > 12:
                    out.append({"ts": last[n] + 60, "device": n, "type": "host down",
                                "text": "host stopped reporting", "status": "ticketed"})
                    out.append({"ts": r["ts"] + 30, "device": n, "type": "host down (recovered)",
                                "text": "host reporting again", "status": "cancelled (resolved before ticketing)"})
                last[n] = r["ts"]
                if r["name"] == "ha_state":
                    st = r["labels"]["state"]
                    if n in ha and ha[n] != st and st in ("master", "backup"):
                        prio = self.topo["nodes"][n].get("cluster_prio")
                        code = f"HA:VRRP:{'PRI' if prio == 1 else 'SEC'}:{'MASTER' if st == 'master' else 'SLAVE'}"
                        out.append({"ts": r["ts"] + 20, "device": n, "type": "HA role change", "text": code,
                                    "status": "ticketed" if code.endswith("SEC:MASTER") else "cancelled (resolved before ticketing)"})
                    ha[n] = st
                elif r["name"] == "tunnel_status":
                    k = (n, r["labels"]["tunnel"])
                    if tun.get(k, 0) != 3 and r["value"] == 3 and k in tun:
                        out.append({"ts": r["ts"] + 90, "device": n, "type": "WAN tunnel down",
                                    "text": f"tunnel {r['labels']['tunnel']} to {r['labels']['remote_host']} down",
                                    "status": "open"})
                    tun[k] = r["value"]
            self._cache["alerts"] = [x for x in out if x["ts"] <= self.now]
        return [x for x in self._cache["alerts"] if a <= x["ts"] <= b]

    def list_alerts(self, device=None, site=None, type=None, start=None, end=None, limit=None):
        """Monitoring alerts, newest first. About a third cancel themselves."""
        a, b = self._time(start, self.now - 86400), self._time(end, self.now)
        al = self._alerts(a, b, device, site)
        if type:
            al = [x for x in al if type.lower() in x["type"].lower()]
        al.sort(key=lambda x: -x["ts"])
        res = self._cap([{"time": iso(x["ts"]), "device": x["device"], "type": x["type"], "text": x["text"],
                          "status": x["status"]} for x in al], limit)
        res.update(start=iso(a), end=iso(b), order="newest first")
        return res

    def _alerts(self, a, b, device, site):
        return [x for x in self._real_alerts(a, b) if (not device or x["device"] == device)
                and (not site or self.topo["nodes"][x["device"]].get("site") == site)]

    def netbox_get(self, path, params=None):
        """Read-only GET on the NetBox REST API, e.g. path="/api/dcim/devices/",
        params={"site": "aaa"}. Results are paginated by NetBox (limit/offset)."""
        from ..netbox.client import NetBox
        if not str(path).startswith("/api/") or ".." in str(path):
            raise ToolError("path must start with /api/")
        if "netbox" not in self._cache:
            self._cache["netbox"] = NetBox()
        params = dict(params or {})
        params.setdefault("limit", 50)
        params["limit"] = min(int(params["limit"]), 200)
        try:
            res = self._cache["netbox"].get(path, **params)
        except RuntimeError as e:
            raise ToolError(str(e)[:400])
        return _slim(res)

    def _nb(self):
        from ..netbox.client import NetBox
        if "netbox" not in self._cache:
            self._cache["netbox"] = NetBox()
        return self._cache["netbox"]

    def _nb_path(self, object_type):
        if not NB_TYPES:
            nb = self._nb()
            for base in ("/api/core/object-types/", "/api/extras/object-types/"):
                try:
                    off = 0
                    while True:
                        page = nb.get(base, limit=200, offset=off)
                        for t in page["results"]:
                            key = f"{t['app_label']}.{t['model']}"
                            ep = t.get("rest_api_endpoint")
                            if not ep and t.get("app_label") in _NB_APPS:      # older NetBox: derive it
                                m = t["model"]
                                plural = _NB_PLURAL.get(m, m + "es" if m.endswith(("s", "x")) else m + "s")
                                ep = f"/api/{t['app_label']}/{_NB_HYPHEN.get(m, plural)}/"
                            if ep:
                                NB_TYPES[key] = ep
                        off += 200
                        if not page.get("next"):
                            break
                    break
                except RuntimeError:
                    continue
        if object_type not in NB_TYPES:
            raise ToolError(f"unknown object_type {object_type!r}; examples: dcim.device, dcim.interface, "
                            "dcim.site, dcim.cable, circuits.circuit, circuits.circuittermination, "
                            "ipam.ipaddress, ipam.prefix, tenancy.tenant")
        return NB_TYPES[object_type]

    def netbox_get_objects(self, object_type, filters=None, fields=None, brief=None, limit=None,
                           offset=None, ordering=None):
        """As the community NetBox MCP server: a page (count, next, previous, results) of
        full records unless `fields` picks some; default 5 per page, at most 100."""
        params = dict(filters or {})
        params["limit"] = max(1, min(int(limit or 5), 100))
        if offset:
            params["offset"] = int(offset)
        if fields:
            params["fields"] = ",".join(fields) if isinstance(fields, list) else fields
        if brief:
            params["brief"] = "1"
        if ordering:
            params["ordering"] = ordering if isinstance(ordering, str) else ",".join(ordering)
        try:
            return self._nb().get(self._nb_path(object_type), **params)
        except RuntimeError as e:
            raise ToolError(str(e)[:400])

    def netbox_get_object_by_id(self, object_type, object_id, fields=None, brief=None):
        params = {}
        if fields:
            params["fields"] = ",".join(fields) if isinstance(fields, list) else fields
        if brief:
            params["brief"] = "1"
        try:
            return self._nb().get(f"{self._nb_path(object_type)}{int(object_id)}/", **params)
        except RuntimeError as e:
            raise ToolError(str(e)[:400])

    def netbox_search_objects(self, query, object_types=None, limit=None):
        out = {}
        for t in object_types or ["dcim.device", "dcim.site", "dcim.interface", "circuits.circuit",
                                  "ipam.ipaddress", "tenancy.tenant"]:
            try:
                r = _slim(self._nb().get(self._nb_path(t), q=query, limit=min(int(limit or 10), 50)))
            except RuntimeError as e:
                raise ToolError(str(e)[:400])
            if r.get("results"):
                out[t] = r["results"]
        return out

    def netbox_get_changelogs(self, filters=None, limit=None):
        params = dict(filters or {})
        params["limit"] = min(int(limit or 20), 100)
        try:
            return _slim(self._nb().get("/api/core/object-changes/", **params))
        except RuntimeError as e:
            raise ToolError(str(e)[:400])

    # ---- Zabbix-shaped monitoring and SQL log store (research backbone tool surface)
    def _zbx(self):
        if "zabbix" not in self._cache:
            from .zabbix import Zabbix
            nodes = self.topo["nodes"]
            extra = self._inv()[0]["zabbix_hosts"] if self.topo.get("kind") == "backbone" else ()
            # by default, packets dropped inside equipment that is not ours do not show on our counters;
            # profile show_drops counts them on the sending router (an observability factor for experiments)
            hidden = (lambda dev, ifn: False) if "show_drops" in self.profile else \
                (lambda dev, ifn: nodes[nodes[dev]["interfaces"][ifn]["peer"]]["role"] in HIDDEN_ROLES)
            self._cache["zabbix"] = Zabbix(self, hidden, extra, self._timeline())
        return self._cache["zabbix"]

    def zabbix(self, op, args):
        a = dict(args or {})
        a.update(a.pop("extra_params", None) or {})
        for k in ("output", "raw_json", "sortfield", "selectHosts", "selectItems", "selectTags"):
            a.pop(k, None)
        fn = getattr(self._zbx(), op, None)
        if fn is None:
            raise ToolError(f"unknown Zabbix operation {op!r}")
        return fn(**a)

    def _ch(self):
        if "ch" not in self._cache:
            from . import logsql
            nodes = self.topo["nodes"]
            self._cache["ch"] = logsql.load(self.dir, self.now, lambda d: d in nodes and nodes[d]["role"] in ROUTER_ROLES,
                                            self._sim_logs())
        return self._cache["ch"]

    def sql_execute(self, command):
        from . import logsql
        res = logsql.execute(self._ch(), command)
        if "error" in res:
            raise ToolError(res["error"])
        return res

    def sql_show_all_tables(self):
        self._ch()
        return {"default": ["la_event_types", "la_logs", "la_logs_hourly"]}

    def sql_show_table_infos(self, tables=None):
        from . import logsql
        self._ch()
        return {t: logsql.TABLE_INFO[t] for t in (tables or logsql.TABLE_INFO) if t in logsql.TABLE_INFO}

    def _inv(self):
        if "inv" not in self._cache:
            from ..sim import inventory
            import json as _j
            seed = _j.load(open(f"{self.dir}/ground_truth.json"))["seed"]
            self._cache["inv"] = (inventory.build(self.topo, seed), seed)
        return self._cache["inv"]

    def _timeline(self):
        """Shared event timeline of the record-only routers (backbone runs), or None."""
        if "timeline" not in self._cache:
            tl = None
            if self.topo.get("kind") == "backbone":
                from ..sim.timeline import Timeline
                inv, seed = self._inv()
                gt = json.load(open(f"{self.dir}/ground_truth.json"))
                rr = [(k, n["loopback"]) for k, n in sorted(self.topo["nodes"].items()) if n.get("reflector")]
                t0 = gt["timestamps"]["traffic_start"] - 30
                t1 = gt["timestamps"].get("end") or (t0 + 3600)
                tl = Timeline([h for h in inv["zabbix_hosts"] if h["enabled"]], rr, seed, t0, t1,
                              gt["scenario"].get("sim"))
                path = f"{self.dir}/ground_truth/sim_timeline.json"      # ground truth next to the telemetry
                doc = json.dumps({"seed": seed, "delays": __import__("netsim.sim.timeline", fromlist=["DELAYS"]).DELAYS,
                                  "events": tl.describe()}, indent=1)
                if not os.path.exists(path) or open(path).read() != doc:     # derived from seed and delays
                    with open(path, "w") as f:
                        f.write(doc)
            self._cache["timeline"] = tl
        return self._cache["timeline"]

    def _sim_logs(self):
        """Syslog records that follow from the timeline, on record-only routers and on the
        emulated routers at the other end, up to now."""
        if "sim_logs" not in self._cache:
            from ..sim import simlogs
            tl = self._timeline()
            pids = {}
            if tl is not None:
                with open(f"{self.dir}/telemetry/syslog.jsonl") as f:
                    for line in f:
                        r = json.loads(line)
                        if r.get("pid"):
                            pids[(r["node"], r["program"])] = r["pid"]
            self._cache["sim_logs"] = [r for r in simlogs.records(tl, pids) if r["ts"] <= self.now] if tl else []
        return self._cache["sim_logs"]

    def _ciena(self):
        if "ciena" not in self._cache and os.path.exists(f"{self.dir}/ciena.json"):
            from .ciena import CienaStatic          # a lab with its own optical inventory
            with open(f"{self.dir}/ciena.json") as f:
                self._cache["ciena"] = CienaStatic(json.load(f))
        if "ciena" not in self._cache:
            from .ciena import Ciena
            inv, seed = self._inv()
            cnt, _ = self._stream("counters")
            last = {}
            for r in cnt:
                last[(r["node"], r["if"])] = r["oper"]
            self._cache["ciena"] = Ciena(self.topo, inv, seed, {k for k, v in last.items() if v == "down"})
        return self._cache["ciena"]

    def ciena_search_tools(self, query=None, pattern=None):
        return self._ciena().search_tools(pattern or query)

    def ciena_call_tool(self, name, arguments=None):
        return self._ciena().call(name, arguments)

    def _cli_templates(self):
        """Blocks a running customer router printed, used as the format for record-only ones."""
        if "cli_tpl" not in self._cache:
            from . import devcli
            tpl = {"bgp": {}}
            for dev, s in sorted(self.snap.items()):
                n = self.topo["nodes"].get(dev, {})
                if n.get("role") != "cpe" or not n.get("uplink_if"):
                    continue
                get = lambda c: (s["commands"].get(c) or {}).get("stdout") or ""
                blocks = devcli._blocks(get("show interface"), r"^Interface \S+ is ")
                up = [b for b in blocks if b.startswith(f"Interface {n['uplink_if']} is up, line protocol is up")]
                nb = devcli._blocks(get("show bgp neighbors"), r"^BGP neighbor is ")
                est = {re.match(r"BGP neighbor is ([\d.]+)", b).group(1): b for b in nb if "BGP state = Established" in b}
                if up and est:
                    tpl.update(interface=up[0], bgp=est, bgp_local=n["loopback"], bgp_name=dev)
                    break
            self._cache["cli_tpl"] = tpl
        return self._cache["cli_tpl"]

    def _sim_port(self, device, command):
        from . import devcli
        m = re.match(r"show interfaces (\S+)", " ".join(command.split()), re.I)
        tl = self._timeline()
        if not m or tl is None:
            return None
        c = next((c for c in tl.cpes.values() if c["pe"] == device and c["pe_if"] == m.group(1)), None)
        tpl = self._cli_templates().get("interface")
        if c is None or not tpl or device not in self.snap:
            return None
        now, name = self.snap[device]["ts"], c["netbox"]
        downs = [(s, e) for s, e in tl.line.get(name, ()) if tl.t0 <= s <= now]
        up = tl.line_up(name, now)
        return devcli.sim_interface(tpl, m.group(1), f"access to {name}", 1600, c["pe_ip"] + "/31", up, len(downs),
                                    downs[-1][0] if downs else None,
                                    (downs[-1][1] if up else (downs[-2][1] if len(downs) > 1 else tl.t0 - 40)) if downs
                                    else tl.t0 - 40, f"{device}/{m.group(1)}")

    def device_find_device_commands(self, query=None, device=None):
        from . import devcli
        res = devcli.find(query)
        if "error" in res:
            raise ToolError(res["error"])
        return res

    def device_run_device_command(self, device, command):
        from . import devcli
        if "no_cli" in self.profile:
            raise ToolError("no live device access in this environment")
        n = self.topo["nodes"].get(device)
        tl = self._timeline()
        sim = None
        if n is None and tl is not None:              # a managed customer router that exists on record only
            sim = next((c for c in tl.cpes.values() if device in (c["netbox"], c["host"], c["name"])), None)
        if sim is None and (n is None or n["role"] in HIDDEN_ROLES or n["role"] not in ROUTER_ROLES):
            raise ToolError(f"no CLI access to {device!r} (CLI is limited to Backbone and CPE routers)")
        safety, reason = devcli.verdict(command)
        if safety == "unknown":
            raise ToolError("command not in the command library; use device_find_device_commands")
        if safety == "deny":
            raise ToolError(f"command denied by the guard: {reason}")
        if sim is not None:
            out = devcli.answer_sim(command, tl, sim, self.now, self._cli_templates(),
                                    {i["name"]: i for i in self._inv()[0]["interfaces"] if i["device"] == sim["netbox"]})
            if out is None:
                raise ToolError("timeout waiting for device response")
            return {"device": device, "command": command, "time": iso(self.now), "output": out}
        port = self._sim_port(device, command)        # a port of this router whose far end is record-only
        if port is not None:
            return {"device": device, "command": command, "time": iso(self.snap[device]["ts"]), "output": port}
        s = self.snap.get(device)
        if s is None:
            raise ToolError("timeout waiting for device response")
        up = self._uptime_series(device, self.now - 1, self.now, True)
        out = devcli.answer(command, s, up[0]["points"][-1][1] if up and up[0]["points"] else 0)
        if out is None:
            raise ToolError("timeout waiting for device response")
        return {"device": device, "command": command, "time": iso(s["ts"]), "output": out}

    def list_vtysh_commands(self):
        return {"commands": V.commands(self.topo),
                "note": "read-only; run on one device at a time; no arguments beyond these"}

    def run_vtysh_command(self, device, command):
        if "no_cli" in self.profile:
            raise ToolError("no live device access in this environment")
        self._device(device, ROUTER_ROLES)
        cmd = V.normalize(command)
        allowed = {V.normalize(c): c for c in V.commands(self.topo)}
        if cmd not in allowed:
            raise ToolError(f"command not allowed: {command!r}; use list_vtysh_commands")
        s = self.snap.get(device)
        if s is None:
            raise ToolError("no live access to this device (no snapshot in this run)")
        r = s["commands"][allowed[cmd]]
        out = {"device": device, "command": allowed[cmd], "time": iso(s["ts"]), "exit_code": r["rc"],
               "output": r["stdout"]}
        if r["stderr"].strip() or r["rc"]:
            out["error"] = (r["stderr"].strip() or r["stdout"].strip())[:2000]
        return out


_DROP = {"url", "display", "display_url", "created", "last_updated", "tags", "_occupied", "connected_endpoints",
         "connected_endpoints_type", "connected_endpoints_reachable", "link_peers", "link_peers_type", "cable",
         "cable_end", "wireless_link", "wireless_lans", "l2vpn_termination", "mark_connected", "vdcs", "module",
         "lag", "bridge", "parent", "rf_role", "rf_channel", "rf_channel_frequency", "rf_channel_width",
         "tx_power", "poe_mode", "poe_type", "wwn", "untagged_vlan", "tagged_vlans", "qinq_svlan",
         "vlan_translation_policy", "mode", "duplex", "speed", "mgmt_only", "primary_mac_address", "mac_address",
         "mac_addresses", "count_ipaddresses", "count_fhrp_groups", "vrf", "label", "enabled", "comments_html"}


def _slim(x):
    """Drop empty and bookkeeping fields from NetBox JSON so results stay readable."""
    if isinstance(x, list):
        return [_slim(i) for i in x]
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k in _DROP or v in (None, "", [], {}) or (k.endswith("_count") and k != "interface_count"):
                continue
            if k == "assigned_object" and isinstance(v, dict):
                dev = v.get("device") or {}
                out[k] = {"device": dev.get("name") if isinstance(dev, dict) else dev, "interface": v.get("name")}
            elif isinstance(v, dict) and isinstance(v.get("device"), dict) and "name" in v:
                out[k] = f"{v['device'].get('name')}:{v['name']}"       # an interface reference
            elif isinstance(v, dict) and "id" in v and ("name" in v or "display" in v) and k not in ("results",):
                out[k] = v.get("name") or v.get("display")          # nested object -> its name
            elif isinstance(v, dict) and set(v) == {"value", "label"}:
                out[k] = v["value"]
            else:
                out[k] = _slim(v)
        return out
    return x


def _compress(pts):
    """Collapse runs of equal values: keep the first and last point of each run."""
    out = []
    for i, p in enumerate(pts):
        if 0 < i < len(pts) - 1 and pts[i - 1][1] == p[1] == pts[i + 1][1]:
            continue
        out.append(p)
    return out


def _ip_in(ip, spec):
    try:
        if "/" in spec:
            return ipaddress.ip_address(ip) in ipaddress.ip_network(spec, strict=False)
        return ip == spec
    except ValueError:
        return False
