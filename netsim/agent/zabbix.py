"""Zabbix-shaped view of a run: hosts, items, history, triggers, events, problems.

Built from the run's recorded telemetry (counters and metrics up to the
analysis time) and answered in Zabbix's formats: lists of rows whose ids,
clocks, codes and values are strings. Only the operator's routers are hosts.
Items per host:
  net.if.status[ifOperStatus.N]      1 up, 2 down
  net.if.in[ifHCInOctets.N] / net.if.out[ifHCOutOctets.N]          bps
  net.if.in.discards[ifInDiscards.N] / net.if.out.discards[...]    per second
  net.if.in.errors[ifInErrors.N] / net.if.out.errors[...]          per second
  bgp.peer.state[ADDR]               6 established, 1 idle
  isis.adjacency.count, ldp.session.count
  icmpping                           1 while the host reports, else 0
  system.uptime
Triggers: link down per interface, BGP peer down, host unavailable. Events are
the problem (value 1) and recovery (value 0) transitions of those triggers.
"""
import collections

BGP = {1.0: "6", 0.0: "1"}


class Zabbix:
    def __init__(self, run, hidden_peer, extra_hosts=(), timeline=None):
        self.run, self.now = run, run.now
        self.extra = list(extra_hosts)
        self.tl = timeline
        self.hidden_peer = hidden_peer            # (device, ifname) -> True if the far end is not ours
        nodes = run.topo["nodes"]
        self.hosts = {}
        # the technical host name is not the inventory name; the visible name usually is
        self.display, self.disabled, self.node_of = {}, {}, {}
        for k, name in enumerate(sorted(n for n, v in nodes.items() if v["role"] in ("backbone", "cpe", "gateway",
                                                                                        "spine", "leaf")), 1):
            tech = f"{name}.mgmt.net.example" if run.topo.get("kind") == "backbone" else name
            self.hosts[str(10300 + k)] = tech
            self.display[tech] = name
            self.node_of[tech] = name
        self.hostid = {v: k for k, v in self.hosts.items()}
        self.items, self.series = {}, {}
        self._build()
        self.triggers, self.events = {}, []
        self._simulated()
        self._events()

    def _simulated(self):
        """Monitored hosts that are records only. Their values, the values of the backbone
        router port each hangs off, and the reflectors' BGP sessions with them all come
        from the shared timeline (netsim/sim/timeline.py), sampled like real items."""
        tl, now, inf = self.tl, self.now, float("inf")
        tech_of = {v: k for k, v in self.node_of.items()}
        for k, h in enumerate(self.extra, 1):
            hid = str(20000 + k)
            self.hosts[hid] = h["host"]
            self.hostid[h["host"]] = hid
            self.display[h["host"]] = h["name"]
            self.disabled[hid] = not h["enabled"]
        if tl is None:
            return
        for h in self.extra:
            name = h["netbox"]
            if name not in tl.cpes:
                continue                              # a disabled host collects nothing
            host, pe = h["host"], tech_of[h["pe"]]
            since = [s for s, e in tl.line.get(name, ()) if e == inf and s < tl.t0]
            # the router answers its own polls only while its one line is up
            grid = [t for t in tl.grid(host, tl.t0, now) if tl.line_up(name, t)]
            allg = tl.grid(host, tl.t0, now)
            ping = ([(since[0], 0)] if since else []) + [(t, 1 if tl.line_up(name, t) else 0) for t in allg]
            pid = self._add(host, "icmpping", "ICMP ping", "", ping)
            self.meta[pid] = ("ping", host, None, "ICMP ping", "ping")
            label = f"Interface eth1(access to {h['pe']})"
            old = [(since[0] - 60, 1)] if since else []
            sid = self._add(host, "net.if.status[ifOperStatus.1]", f"{label}: Operational status", "",
                            old + [(t, 1) for t in grid])
            self.meta[sid] = ("link", host, "eth1", label, "access")
            self._add(host, "net.if.in[ifHCInOctets.1]", f"{label}: Bits received", "bps",
                      [(t, tl.traffic(name, t)[0]) for t in grid])
            self._add(host, "net.if.out[ifHCOutOctets.1]", f"{label}: Bits sent", "bps",
                      [(t, tl.traffic(name, t)[1]) for t in grid])
            self._add(host, "net.if.in.errors[ifInErrors.1]", f"{label}: Inbound packets with errors", "",
                      [(t, tl.error_rate(name, t)) for t in grid], "0")
            for key, nm in (("net.if.in.discards[ifInDiscards.1]", "Inbound packets discarded"),
                            ("net.if.out.discards[ifOutDiscards.1]", "Outbound packets discarded"),
                            ("net.if.out.errors[ifOutErrors.1]", "Outbound packets with errors")):
                self._add(host, key, f"{label}: {nm}", "", [(t, 0.0) for t in grid], "0")
            for rr, rr_ip in tl.reflectors:
                bid = self._add(host, f"bgp.peer.state[{rr_ip}]", f"BGP peer {rr_ip} ({rr}): state", "",
                                [(t, 6 if tl.bgp_up(name, t) else 1) for t in grid])
                self.meta[bid] = ("bgp", host, rr_ip, f"BGP peer {rr_ip} ({rr})", "bgp")
            self._add(host, "isis.adjacency.count", "IS-IS adjacencies up", "",
                      [(t, 1 if tl.igp_up(name, t) else 0) for t in grid])
            self._add(host, "ldp.session.count", "LDP sessions operational", "",
                      [(t, 1 if tl.igp_up(name, t) else 0) for t in grid])
            self._add(host, "system.uptime", "System uptime", "uptime",
                      [(grid[-1], round(tl.uptime(name, grid[-1])))] if grid else [])
            # the other end of the line: a port on a running backbone router
            idx = h["pe_if"][3:]
            pg = tl.grid(pe, tl.t0, now)
            plabel = f"Interface {h['pe_if']}(access to {name})"
            psid = self._add(pe, f"net.if.status[ifOperStatus.{idx}]", f"{plabel}: Operational status", "",
                             ([(since[0], 2)] if since else []) + [(t, 1 if tl.line_up(name, t) else 2) for t in pg])
            self.meta[psid] = ("link", pe, h["pe_if"], plabel, "access")
            self._add(pe, f"net.if.in[ifHCInOctets.{idx}]", f"{plabel}: Bits received", "bps",
                      [(t, tl.traffic(name, t)[1]) for t in pg])
            self._add(pe, f"net.if.out[ifHCOutOctets.{idx}]", f"{plabel}: Bits sent", "bps",
                      [(t, tl.traffic(name, t)[0]) for t in pg])
            self._add(pe, f"net.if.in.errors[ifInErrors.{idx}]", f"{plabel}: Inbound packets with errors", "",
                      [(t, tl.error_rate(name, t)) for t in pg], "0")
            for key, nm in ((f"net.if.in.discards[ifInDiscards.{idx}]", "Inbound packets discarded"),
                            (f"net.if.out.discards[ifOutDiscards.{idx}]", "Outbound packets discarded"),
                            (f"net.if.out.errors[ifOutErrors.{idx}]", "Outbound packets with errors")):
                self._add(pe, key, f"{plabel}: {nm}", "", [(t, 0.0) for t in pg], "0")
            # the reflectors' view of this router's BGP sessions
            for rr, _ in tl.reflectors:
                rh = tech_of[rr]
                old = [(s, 1) for s, e in tl.bgp.get(name, ()) if e == inf and s < tl.t0][:1]
                rid = self._add(rh, f"bgp.peer.state[{h['loopback']}]", f"BGP peer {h['loopback']} ({name}): state", "",
                                old + [(t, 6 if tl.bgp_up(name, t) else 1) for t in tl.grid(rh, tl.t0, now)])
                self.meta[rid] = ("bgp", rh, h["loopback"], f"BGP peer {h['loopback']} ({name})", "bgp")

    # ---------------------------------------------------------------- build
    def _add(self, host, key, name, units, pts, vt="3"):
        hid = self.hostid[host]
        self._n = getattr(self, "_n", {})
        self._n[hid] = self._n.get(hid, 0) + 1
        iid = str(int(hid) * 10000 + self._n[hid])
        last = pts[-1] if pts else None
        prev = pts[-2] if len(pts) > 1 else None
        self.items[iid] = {"itemid": iid, "hostid": hid, "name": name, "key_": key, "type": "20", "status": "0",
                           "state": "0", "value_type": vt, "units": units, "delay": "5s",
                           "lastvalue": _s(last[1]) if last else "0", "lastclock": str(int(last[0])) if last else "0",
                           "prevvalue": _s(prev[1]) if prev else "0", "error": ""}
        self.series[iid] = pts
        return iid

    def _build(self):
        nodes = self.run.topo["nodes"]
        cnt, _ = self.run._stream("counters")
        by = collections.defaultdict(list)
        for r in cnt:
            by[(r["node"], r["if"])].append(r)
        met, _ = self.run._stream("metrics")
        bym = collections.defaultdict(list)
        seen = collections.defaultdict(list)
        for r in met:
            seen[r["node"]].append(r["ts"])
            if r["name"] == "bgp_peer_up":
                bym[(r["node"], "bgp", r["labels"].get("peer"), r["labels"].get("peer_host", ""))].append((r["ts"], r["value"]))
            elif r["name"] in ("isis_adjacencies_total", "ldp_sessions_total"):
                bym[(r["node"], r["name"])].append((r["ts"], r["value"]))
        self.meta = {}
        for host in list(self.hosts.values()):
            node = self.node_of[host]
            n = nodes[node]
            for ifn, i in sorted(n["interfaces"].items()):
                if i["kind"] == "tunnel" or not ifn.startswith("eth"):
                    continue
                idx = ifn[3:]
                rs = by.get((node, ifn), [])
                far = i.get("far", i["peer"])
                label = f"Interface {ifn}({i['kind']} to {far if not nodes[i['peer']]['role'] == 'host' else 'client'})"
                st = [(r["ts"], 1 if r["oper"] == "up" else 2) for r in rs]
                sid = self._add(host, f"net.if.status[ifOperStatus.{idx}]", f"{label}: Operational status", "", st)
                self.meta[sid] = ("link", host, ifn, label, i["kind"])
                rate = lambda k, scale=1.0: [(b["ts"], round(max(0, b[k] - a[k]) * scale / max(1e-6, b["ts"] - a["ts"]), 2))
                                             for a, b in zip(rs, rs[1:])]
                self._add(host, f"net.if.in[ifHCInOctets.{idx}]", f"{label}: Bits received", "bps", rate("rx_bytes", 8))
                self._add(host, f"net.if.out[ifHCOutOctets.{idx}]", f"{label}: Bits sent", "bps", rate("tx_bytes", 8))
                hide = self.hidden_peer(node, ifn)      # drops inside equipment that is not ours are not ours to count
                outd = [(t, 0.0) for t, _ in rate("tx_dropped")] if hide else \
                    [(t, round(v + w, 2)) for (t, v), (_, w) in zip(rate("tx_dropped"), rate("tx_discards"))]
                self._add(host, f"net.if.in.discards[ifInDiscards.{idx}]", f"{label}: Inbound packets discarded", "",
                          rate("rx_dropped"), "0")
                self._add(host, f"net.if.out.discards[ifOutDiscards.{idx}]", f"{label}: Outbound packets discarded", "",
                          outd, "0")
                self._add(host, f"net.if.in.errors[ifInErrors.{idx}]", f"{label}: Inbound packets with errors", "",
                          rate("rx_errors"), "0")
                self._add(host, f"net.if.out.errors[ifOutErrors.{idx}]", f"{label}: Outbound packets with errors", "",
                          rate("tx_errors"), "0")
            for key, pts in sorted(bym.items(), key=lambda x: str(x[0])):
                if key[0] != node:
                    continue
                if key[1] == "bgp":
                    iid = self._add(host, f"bgp.peer.state[{key[2]}]", f"BGP peer {key[2]} ({key[3]}): state", "",
                                    [(t, 6 if v else 1) for t, v in pts])
                    self.meta[iid] = ("bgp", host, key[2], f"BGP peer {key[2]} ({key[3]})", "bgp")
                else:
                    self._add(host, "isis.adjacency.count" if "isis" in key[1] else "ldp.session.count",
                              "IS-IS adjacencies up" if "isis" in key[1] else "LDP sessions operational", "", pts)
            ts = sorted(set(round(t) for t in seen[node]))
            ping = []
            for a, b in zip(ts, ts[1:]):
                ping.append((a, 1))
                if b - a > 12:
                    ping += [(t, 0) for t in range(int(a) + 5, int(b), 5)]
            if ts:
                ping.append((ts[-1], 1))
            pid = self._add(host, "icmpping", "ICMP ping", "", ping)
            self.meta[pid] = ("ping", host, None, "ICMP ping", "ping")
            up = [(i["points"][-1]) for i in self.run._uptime_series(node, self.now - 1, self.now, True)]
            self._add(host, "system.uptime", "System uptime", "uptime",
                      [(self.now, up[0][1])] if up and up[0] else [])

    def _events(self):
        eid = 7000000
        for iid, (kind, host, obj, label, sub) in sorted(self.meta.items()):
            tid = str(int(iid) + 500000)
            desc = {"link": f"{host}: {label}: Link down", "bgp": f"{host}: {label} is down",
                    "ping": f"{host}: Unavailable by ICMP ping"}[kind]
            prio = "4" if kind == "ping" or sub in ("core", "access") else "3" if kind == "bgp" else "2"
            bad = (lambda v: v == 2) if kind == "link" else (lambda v: v == 1) if kind == "bgp" else (lambda v: v == 0)
            state, open_ev, last_change = False, None, 0
            for t, v in self.series[iid]:
                if bad(v) and not state:
                    eid += 1
                    open_ev = {"eventid": str(eid), "source": "0", "object": "0", "objectid": tid, "clock": str(int(t)),
                               "ns": "0", "value": "1", "acknowledged": "0", "name": desc, "severity": prio,
                               "r_eventid": "0", "suppressed": "0", "hosts": [{"hostid": self.hostid[host]}]}
                    self.events.append(open_ev)
                    state, last_change = True, t
                elif not bad(v) and state:
                    eid += 1
                    open_ev["r_eventid"] = str(eid)
                    self.events.append({"eventid": str(eid), "source": "0", "object": "0", "objectid": tid,
                                        "clock": str(int(t)), "ns": "0", "value": "0", "acknowledged": "0",
                                        "name": desc, "severity": "0", "r_eventid": "0", "suppressed": "0",
                                        "hosts": [{"hostid": self.hostid[host]}]})
                    state, last_change = False, t
            self.triggers[tid] = {"triggerid": tid, "description": desc, "priority": prio, "status": "0",
                                  "value": "1" if state else "0", "lastchange": str(int(last_change)), "state": "0",
                                  "comments": "", "hosts": [{"hostid": self.hostid[host]}], "itemid": iid}
        self.events.sort(key=lambda e: int(e["clock"]))

    # ------------------------------------------------------------------ API
    @staticmethod
    def _ids(v):
        return None if v is None else {str(x) for x in (v if isinstance(v, list) else [v])}

    @staticmethod
    def _match(row, flt=None, search=None):
        for k, want in (flt or {}).items():
            want = [str(x) for x in (want if isinstance(want, list) else [want])]
            if str(row.get(k, "")) not in want:
                return False
        for k, want in (search or {}).items():
            if str(want).lower() not in str(row.get(k, "")).lower():
                return False
        return True

    def host_get(self, hostids=None, filter=None, search=None, limit=None, **_):
        ids = self._ids(hostids)
        rows = [{"hostid": h, "host": n, "name": self.display.get(n, n), "status": "1" if self.disabled.get(h) else "0",
                 "maintenance_status": "0", "maintenanceid": "0", "description": "", "flags": "0", "proxyid": "0"}
                for h, n in self.hosts.items() if ids is None or h in ids]
        rows = [r for r in rows if self._match(r, filter, search)]
        return rows[:int(limit or 100)]

    def item_get(self, hostids=None, itemids=None, filter=None, search=None, limit=None, **_):
        hs, ii = self._ids(hostids), self._ids(itemids)
        rows = [i for i in self.items.values() if (hs is None or i["hostid"] in hs) and (ii is None or i["itemid"] in ii)
                and self._match(i, filter, search)]
        return rows[:int(limit or 100)]

    def history_get(self, itemids=None, time_from=None, time_till=None, sortorder="ASC", limit=None, **_):
        ii = self._ids(itemids) or set()
        a = float(time_from) if time_from is not None else self.now - 3600
        b = min(float(time_till) if time_till is not None else self.now, self.now)
        rows = [{"itemid": i, "clock": str(int(t)), "value": _s(v), "ns": str(int((t % 1) * 1e9))}
                for i in ii if i in self.series for t, v in self.series[i] if a <= t <= b]
        rows.sort(key=lambda r: (int(r["clock"]), r["itemid"]), reverse=str(sortorder).upper() == "DESC")
        return rows[:int(limit or 200)]

    def trigger_get(self, triggerids=None, hostids=None, only_true=None, filter=None, search=None, limit=None, **_):
        ti, hs = self._ids(triggerids), self._ids(hostids)
        rows = [{k: v for k, v in t.items() if k != "itemid"} for t in self.triggers.values()
                if (ti is None or t["triggerid"] in ti) and (hs is None or t["hosts"][0]["hostid"] in hs)
                and (not only_true or t["value"] == "1") and self._match(t, filter, search)]
        return rows[:int(limit or 100)]

    def event_get(self, time_from=None, time_till=None, hostids=None, objectids=None, eventids=None, value=None,
                  severities=None, sortorder="ASC", limit=None, **_):
        a = float(time_from) if time_from is not None else self.now - 86400
        b = min(float(time_till) if time_till is not None else self.now, self.now)
        hs, ob, ei = self._ids(hostids), self._ids(objectids), self._ids(eventids)
        sev = self._ids(severities)
        rows = [e for e in self.events if a <= int(e["clock"]) <= b
                and (hs is None or e["hosts"][0]["hostid"] in hs) and (ob is None or e["objectid"] in ob)
                and (ei is None or e["eventid"] in ei) and (value is None or e["value"] == str(value))
                and (sev is None or e["severity"] in sev)]
        rows = sorted(rows, key=lambda e: int(e["clock"]), reverse=str(sortorder).upper() == "DESC")
        return rows[:int(limit or 100)]

    def problem_get(self, hostids=None, severities=None, recent=None, limit=None, **_):
        hs, sev = self._ids(hostids), self._ids(severities)
        rows = [dict(e, r_eventid="0") for e in self.events if e["value"] == "1" and e["r_eventid"] == "0"
                and (hs is None or e["hosts"][0]["hostid"] in hs) and (sev is None or e["severity"] in sev)]
        return rows[:int(limit or 100)]


def _s(v):
    return str(int(v)) if float(v) == int(v) else str(v)
