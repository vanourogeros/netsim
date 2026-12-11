"""Hybrid world: an emulated run (the incident, full fidelity) spliced with the
simulated estate (netsim/sim/estate.py) behind one tool interface.

Tool profile "estate" (optionally "estate:<sites>", default 300 sites,
history 7 days). The agent cannot tell from the interface which devices are
emulated; where it can tell from the data, that is a refinement target.
"""
import ipaddress
import json

from ..agent.tools import MAX_LIMIT, Run, ToolError, iso
from .estate import CATALOGUE, DERIVED, HOUR, Estate, _u

HISTORY_S = 7 * 24 * HOUR


def _steady(pts):
    """Value of the first run of equal consecutive points (the series' state once
    the lab had converged), else the first value."""
    for p, q in zip(pts, pts[1:]):
        if p[1] == q[1] and p[0] != q[0]:
            return p[1]
    return pts[0][1]


class HybridRun(Run):
    def __init__(self, run_dir, now_s=None, profile=(), ticket=None, lie=None, incident=None):
        est = next((p for p in profile if p.startswith("estate")), "estate")
        super().__init__(run_dir, now_s, [p for p in profile if not p.startswith("estate")], ticket, lie, incident)
        self.estate_sites = int(est.split(":")[1]) if ":" in est else 250
        n = int(est.split(":")[1]) if ":" in est else 250
        gt = json.load(open(f"{run_dir}/ground_truth.json"))
        self.estate = Estate(gt["seed"], n, {x.get("site") for x in self.topo["nodes"].values()},
                             self._measured_log_rate())
        self.t_lab = gt["timestamps"]["created"]
        self.emulated = {k for k, x in self.topo["nodes"].items() if x["role"] != "isp"}
        self.run_has_noise = any(f["type"] == "log_noise" for f in gt["faults"])

    def _measured_log_rate(self):
        """Refinement from the emulation: simulated gateways log at the median rate
        the emulated gateways show (lines per gateway per minute), so log volume
        does not separate the two kinds of device."""
        recs, _ = self._stream("syslog")
        gws = [k for k, x in self.topo["nodes"].items() if x["role"] == "gateway"]
        if not recs or not gws:
            return 0.5
        span = max(60.0, recs[-1]["ts"] - recs[0]["ts"]) / 60
        per = sorted(sum(1 for r in recs if r["node"] == g) / span for g in gws)
        return min(8.0, max(0.5, per[len(per) // 2]))      # capped: start-up bursts inflate short runs

    def _virtual(self, device):
        return device in self.estate.devices

    def _time(self, v, default):
        return max(super()._time(v, default), self.now - HISTORY_S)

    # -------------------------------------------------------------- inventory
    def list_devices(self, site=None, limit=None):
        devs = super().list_devices(site)["devices"]
        for d in self.estate.devices.values():
            if site and d["site"] != site:
                continue
            devs.append({k: d[k] for k in ("device", "role", "site", "ha", "router_id", "lan", "lan_vip")})
        devs.sort(key=lambda d: d["device"])
        res = self._cap(devs, limit, 200)
        res["devices"] = res.pop("items")
        return res

    def get_hosts_by_ip(self, ip):
        res = super().get_hosts_by_ip(ip)
        if res["matches"]:
            return res
        addr = ipaddress.ip_address(ip)
        for d in self.estate.devices.values():
            if addr in ipaddress.ip_network(d["lan"]) or ip == d["router_id"]:
                res["matches"].append({"device": d["device"], "interface": "eth1" if ip != d["router_id"] else "lo",
                                       "prefix": d["lan"] if ip != d["router_id"] else f"{ip}/32",
                                       "exact": ip in (d["router_id"], d["lan_vip"])})
        return res

    def get_device_interfaces(self, device):
        if not self._virtual(device):
            return super().get_device_interfaces(device)
        d = self.estate.devices[device]
        out = [{"interface": "eth1", "kind": "lan", "mtu": 1500, "ip": d["lan"].replace(".0/24", f".{d['inst'] + 1}/24")}]
        out += [{"interface": f"eth{l + 1}", "kind": "wan", "mtu": 1500, "peer_device": "ISP"} for l in range(1, d["lines"] + 1)]
        out += [{"interface": t["iface"], "kind": "tunnel", "mtu": 1476, "peer_device": t["remote_host"],
                 "tunnel_id": t["tunnel"], "partition": t["partition"],
                 "ospf_cost": 100 if "primary" in t["partition"] else 200} for t in self.estate.tunnels[device]]
        return {"device": device, "interfaces": out}

    def get_isp_lines(self, device=None):
        if device and self._virtual(device):
            d = self.estate.devices[device]
            return {"lines": [{"device": device, "interface": f"eth{l + 1}",
                               "status": "active" if self.estate.line_up(device, l, self.now) or l == 1
                               else "inactive (provisioned, not in use)"} for l in range(1, d["lines"] + 1)]}
        if device is None:
            raise ToolError("device is required (too many lines to list)")
        return super().get_isp_lines(device)

    def get_device_config(self, device):
        if not self._virtual(device):
            return super().get_device_config(device)
        d = self.estate.devices[device]
        conf = [f"hostname {device}", "log syslog errors", "!", "interface eth1", " description LAN",
                " ip ospf area 0", " ip ospf passive", "!"]
        for t in self.estate.tunnels[device]:
            conf += [f"interface {t['iface']}", f" description {t['tunnel']} to {t['remote_host']} ({t['partition']})",
                     " ip ospf area 0", " ip ospf network point-to-point", "!"]
        conf += ["router ospf", f" ospf router-id {d['router_id']}", "!"]
        return {"device": device, "frr_conf": "\n".join(conf) + "\n"}

    def run_vtysh_command(self, device, command):
        if self._virtual(device):
            raise ToolError(f"cannot open a session to {device}: no jump host available in {self.estate.devices[device]['region']}")
        return super().run_vtysh_command(device, command)

    # ---------------------------------------------------------------- metrics
    def list_metrics(self, contains=None, limit=None):
        ms = super().list_metrics()["metrics"]
        have = {m["name"] for m in ms}
        for name, help_ in DERIVED.items():
            if name not in have:
                ms.append({"name": name, "labels": self.estate.metric_names()[name], "help": help_})
        ms += [{"name": n, "labels": [], "help": ""} for n in CATALOGUE]
        if contains:
            ms = [m for m in ms if contains.lower() in m["name"].lower()]
        ms.sort(key=lambda m: m["name"])
        res = self._cap(ms, limit, 100)
        res["metrics"] = res.pop("items")
        return res

    def _derived_real(self, name, device, a, b):
        """Layers the emulation lacks, derived from real telemetry of emulated gateways."""
        recs, _ = self._stream("metrics")
        out = {}
        if name == "ipsec_ike_sa_up":
            for r in recs:
                if r["name"] == "tunnel_status" and a <= r["ts"] <= b and (not device or r["node"] == device):
                    lab = {k: r["labels"][k] for k in ("tunnel", "iface", "remote_host")}
                    out.setdefault((r["node"], tuple(sorted(lab.items()))), []).append([r["ts"], float(r["value"] != 3)])
        elif name == "pathsel_link_state":
            agg = {}
            for r in recs:
                if r["name"] == "line_probe_up" and a <= r["ts"] <= b and (not device or r["node"] == device):
                    k = (r["node"], r["labels"]["line_id"], r["labels"]["iface"], r["ts"])
                    agg[k] = max(agg.get(k, 0.0), r["value"])
            for (node, line, ifn, ts), up in sorted(agg.items(), key=lambda x: x[0][3]):
                out.setdefault((node, (("iface", ifn), ("line_id", line))), []).append([ts, 0.0 if up else 2.0])
        elif name in ("host_cpu_idle_pct", "host_mem_used_pct"):
            for node in sorted(self.emulated):
                if self.topo["nodes"][node]["role"] == "gateway" and (not device or node == device):
                    n = max(1, min(48, int((b - a) / HOUR) + 1))
                    out[(node, ())] = [[a + (b - a) * i / n, self.estate.host_metric(name, node, a + (b - a) * i / n)]
                                       for i in range(n + 1)]
        return out

    def query_metrics(self, name, device=None, labels=None, start=None, end=None,
                      latest_only=False, limit=None):
        if self._hidden(name):
            raise ToolError(f"unknown metric {name!r}; use list_metrics")
        if name in CATALOGUE or name == "system_uptime_s":
            a, b = self._time(start, self.now - 900), self._time(end, self.now)
            if name == "system_uptime_s":
                rows = self._uptime_series(device, max(a, self.t_lab), b, latest_only)
                for dev in sorted(self.estate.devices):
                    if not device or dev == device:
                        up0 = 86400 * (2 + 300 * _u(self.estate.seed, "up", dev))
                        rows.append({"device": dev, "labels": {}, "points": [[iso(t), round(up0 - (self.now - t), 1)]
                                                                             for t in ([b] if latest_only else [a, b])]})
            else:
                devs = sorted(list(self.estate.devices) + [d for d in self.emulated
                                                           if self.topo["nodes"][d]["role"] == "gateway"])
                rows = [{"device": d, "labels": {}, "points": [[iso(b), round(1000 * _u(self.estate.seed, name, d), 1)]]}
                        for d in devs if not device or d == device]
            rows.sort(key=lambda r: r["device"])
            res = self._cap(rows, limit)
            res.update(start=iso(a), end=iso(b))
            return res
        if name not in self.estate.metric_names() and name not in DERIVED:
            return super().query_metrics(name, device, labels, start, end, latest_only, limit)
        a, b = self._time(start, self.now - 900), self._time(end, self.now)
        labels = {k: str(v) for k, v in (labels or {}).items()}
        cap = max(1, min(int(limit or 100), MAX_LIMIT))
        rows, total = [], 0

        def add(node, lab, pts):
            nonlocal total
            if any(dict(lab).get(k) != v for k, v in labels.items()):
                return
            total += 1
            if len(rows) < cap:
                pts = pts[-1:] if latest_only else pts
                rows.append({"device": node, "labels": dict(lab), "points": [[iso(t), v] for t, v in pts]})
        # emulated devices
        if not device or device in self.emulated:
            if name in DERIVED:
                host = name.startswith("host_")
                real = self._derived_real(name, device, a if host else max(a, self.t_lab), b)
            else:
                r = super().query_metrics(name, device, None, max(a, self.t_lab), b, latest_only, MAX_LIMIT)
                real = {}
                for it in r["items"]:
                    real[(it["device"], tuple(sorted(it["labels"].items())))] = it["points"]
            for (node, lab), pts in sorted(real.items()):
                if pts and isinstance(pts[0][0], str):       # already ISO from the base class
                    if any(dict(lab).get(k) != v for k, v in labels.items()):
                        continue
                    total += 1
                    if len(rows) < cap:
                        if a < self.t_lab - 60 and not latest_only:      # steady state before the lab existed
                            pts = [[iso(a), _steady(pts)]] + pts
                        rows.append({"device": node, "labels": dict(lab), "points": pts})
                else:
                    if a < self.t_lab - 60 and pts and name not in ("host_cpu_idle_pct", "host_mem_used_pct"):
                        pts = [[a, pts[0][1]]] + pts
                    add(node, lab, pts)
        # simulated devices
        otto = "otto" in self.profile
        for dev in sorted(self.estate.devices):
            if device and dev != device:
                continue
            full = len(rows) >= cap and not labels       # past the cap only the series count matters
            for lab, pts in self.estate.series(name, dev, a, b, latest_only or full, otto).items():
                add(dev, lab, pts)
        rows.sort(key=lambda r: r["device"])
        return {"total": total, "returned": len(rows), "truncated": total > len(rows), "items": rows,
                "start": iso(a), "end": iso(b)}

    # ------------------------------------------------------------------- logs
    def query_logs(self, device=None, program=None, contains=None, max_severity=None,
                   start=None, end=None, limit=None):
        """Newest first. Real logs of emulated devices merged with simulated background."""
        a, b = self._time(start, self.now - 900), self._time(end, self.now)
        cap = max(1, min(int(limit or 100), MAX_LIMIT))
        recs, _, _ = self._window("syslog", a, b)

        def keep(r):
            return not ((device and r["node"] != device) or (program and program.lower() not in r["program"].lower())
                        or (contains and contains.lower() not in r["msg"].lower())
                        or (max_severity is not None and r["severity"] > int(max_severity)))
        real = [r for r in recs if keep(r)]
        gws = [d for d in sorted(self.estate.devices) if not device or d == device]
        emu_gw = [d for d in sorted(self.emulated) if self.topo["nodes"][d]["role"] == "gateway"
                  and (not device or d == device)]
        sim, scanned = [], 0
        m_hi, m_lo = int(b // 60), int(a // 60)
        m = m_hi
        budget = 60000                                    # device-minutes generated per call
        while m >= m_lo and len(sim) < cap and scanned < budget:
            for d in gws:
                sim += [r for r in self.estate.log_lines(d, m, self.estate.devices[d]) if a <= r["ts"] <= b and keep(r)]
            if m * 60 < self.t_lab or not self.run_has_noise:   # emulated gateways: before the lab existed,
                                                                # and during it unless the run emitted its own noise
                for d in emu_gw:
                    lan = self.topo["sites"][self.topo["nodes"][d]["site"]]["lan"] if "sites" in self.topo else "10.0.0.0/24"
                    sim += [r for r in self.estate.log_lines(d, m, {"lan": lan}) if a <= r["ts"] <= b and keep(r)]
            scanned += len(gws) + len(emu_gw)
            m -= 1
        complete = m < m_lo
        allr = sorted(real + sim, key=lambda r: -r["ts"])
        items = [{"time": iso(r["ts"]), "device": r["node"], "program": r["program"],
                  "severity": r["severity"], "msg": r["msg"]} for r in allr[:cap]]
        return {"returned": len(items), "truncated": len(allr) > cap or not complete,
                "order": "newest first", "items": items, "start": iso(a), "end": iso(b)}

    def _alerts(self, a, b, device, site):
        out = super()._alerts(max(a, self.t_lab), b, device if device in self.emulated else None, None) \
            if (not device or device in self.emulated) else []
        if site:
            out = [x for x in out if self.topo["nodes"][x["device"]].get("site") == site]
        for dev, d in self.estate.devices.items():
            if (device and dev != device) or (site and d["site"] != site):
                continue
            out += self.estate.alerts(dev, a, b)
        return out

    def query_interface_counters(self, device, interface=None, start=None, end=None, limit=None):
        if not self._virtual(device):
            return super().query_interface_counters(device, interface, start, end, limit)
        a, b = self._time(start, self.now - 900), self._time(end, self.now)
        ifs = [x["interface"] for x in self.get_device_interfaces(device)["interfaces"]]
        ifs = [i for i in ifs if not interface or i == interface]
        d = self.estate.devices[device]
        out, t = [], (a // 5 + 1) * 5
        cap = max(1, min(int(limit or 200), MAX_LIMIT))
        total = int((b - t) // 5 + 1) * len(ifs)
        while t <= b and len(out) < cap:
            for ifn in ifs:
                up = True
                if ifn.startswith("eth") and ifn != "eth1":
                    up = self.estate.line_up(device, int(ifn[3:]) - 1, t)
                rx, tx = self.estate.counter_rates(device, ifn, t) if up else (0.0, 0.0)
                out.append({"time": iso(t + 0.3), "interface": ifn, "oper": "up" if up else "down",
                            "rx_mbps": rx, "tx_mbps": tx, "rx_pps": round(rx * 180, 1), "tx_pps": round(tx * 180, 1),
                            "rx_errors": 0, "tx_errors": 0, "rx_dropped": 0, "tx_dropped": 0,
                            "tx_queue_drops": 0, "tx_backlog_bytes": 0})
            t += 5
        return {"total": max(total, len(out)), "returned": len(out[:cap]), "truncated": total > cap,
                "items": out[:cap], "start": iso(a), "end": iso(b)}

    def query_flows(self, src=None, dst=None, port=None, device=None, start=None, end=None, limit=None):
        """Sampled flow records, newest first; real exporters merged with simulated ones."""
        from ..agent.tools import _ip_in
        a, b = self._time(start, self.now - 900), self._time(end, self.now)
        cap = max(1, min(int(limit or 100), MAX_LIMIT))
        real = []
        if not device or device in self.emulated:
            real = super().query_flows(src, dst, port, device, max(a, self.t_lab), b, MAX_LIMIT)["items"]

        def keep(r):
            return not ((src and not _ip_in(r["src"], src)) or (dst and not _ip_in(r["dst"], dst))
                        or (port and int(port) not in (r["sport"], r["dport"])))
        gws = [d for d in sorted(self.estate.devices) if not device or d == device]
        sim, m, m_lo, scanned = [], int(b // 60), int(a // 60), 0
        while m >= m_lo and len(sim) < cap and scanned < 60000:
            for d in gws:
                sim += [r for r in self.estate.flow_records(d, m) if a <= r["ts"] <= b and keep(r)]
            scanned += len(gws)
            m -= 1
        items = [{"time": iso(r["ts"]), "exporter": r["node"], "in_interface": r["in_if"], "src": r["src"],
                  "dst": r["dst"], "sport": r["sport"], "dport": r["dport"], "proto": r["proto"],
                  "packets": r["packets"], "bytes": r["bytes"], "first": iso(r["t_first"]),
                  "last": iso(r["t_last"]), "sampling": r["sampling"]} for r in sim]
        allr = sorted(real + items, key=lambda r: r["time"], reverse=True)
        return {"returned": len(allr[:cap]), "truncated": len(allr) > cap or m >= m_lo, "order": "newest first",
                "items": allr[:cap], "start": iso(a), "end": iso(b)}
