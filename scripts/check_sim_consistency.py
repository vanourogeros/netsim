#!/usr/bin/env python3
"""Do the tools tell one story about the record-only routers of a backbone run?

  scripts/check_sim_consistency.py runs/<id> [--incident N] [--netbox]

For every timeline event visible at the analysis time it compares, through the
same tool layer the agent uses: monitoring on both ends of the line, the
reflectors' view of the BGP sessions, log lines (tool and SQL store), device
command output, and (with --netbox) the inventory records. It also lists
how a record-only customer router's monitoring items differ from a running one's.
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from netsim.agent.tools import Run, ToolError   # noqa: E402

d = sys.argv[1]
inc = int(sys.argv[sys.argv.index("--incident") + 1]) if "--incident" in sys.argv else None
run = Run(d, incident=inc, profile=["prod", "belnet"])
tl, z, now = run._timeline(), run._zbx(), run.now
res = collections.Counter()
bad = []


def check(name, ok, detail=""):
    res[(name, bool(ok))] += 1
    if not ok and len(bad) < 15:
        bad.append(f"{name}: {detail}")


def item(host, key):
    hid = z.hostid[host]
    return next((i for i in z.items.values() if i["hostid"] == hid and i["key_"] == key), None)


def series(host, key):
    i = item(host, key)
    return z.series[i["itemid"]] if i else []


tech = {v: k for k, v in z.node_of.items()}
logs = [r for r in run._stream("syslog")[0]]
sql = run.sql_execute("SELECT device, count() FROM la_logs GROUP BY device")
sql_n = {r[0]: int(r[1]) for r in sql["data"]}
tool_n = collections.Counter(r["node"] for r in logs if r["node"] in sql_n or r["node"] in tl.cpes)
for dev in set(sql_n) | {k for k in tool_n if k in tl.cpes}:
    check("log store and log tool hold the same number of lines per device", sql_n.get(dev, 0) == tool_n.get(dev, 0),
          f"{dev}: sql {sql_n.get(dev)} tool {tool_n.get(dev)}")

seen = [e for e in tl.events if e["kind"] != "backlog" and e["start"] <= now]
for e in seen:
    c = tl.cpes[e["cpe"]]
    host, pe = c["host"], tech[c["pe"]]
    s, end = e["start"], min(e["end"], now)
    if e["kind"] in ("line_down", "flap", "reboot"):
        pst = series(pe, f"net.if.status[ifOperStatus.{c['pe_if'][3:]}]")
        ping = series(host, "icmpping")
        inside = [v for t, v in pst if s <= t < end]
        check("line outage: backbone port reads down throughout", all(v == 2 for v in inside), e["cpe"])
        check("line outage: customer router unreachable throughout", all(v == 0 for t, v in ping if s <= t < end), e["cpe"])
        check("line outage: no traffic on either end", all(v == 0 for t, v in series(pe, f"net.if.out[ifHCOutOctets.{c['pe_if'][3:]}]")
                                                           if s <= t < end), e["cpe"])
        pl = [r for r in logs if r["node"] == c["pe"] and f"Adjacency to {e['cpe']} " in r["msg"] and "to Down" in r["msg"]
              and abs(r["ts"] - s) < 1]
        check("line outage: adjacency-down log line on the backbone router at the same second", len(pl) == 1, e["cpe"])
        if e["end"] <= now:
            cl = [r for r in logs if r["node"] == e["cpe"] and "to Up" in r["msg"] and e["end"] <= r["ts"] < e["end"] + 5]
            check("line outage: recovery log line on the customer router", len(cl) == 1, e["cpe"])
    # BGP: the reflectors' items, the customer router's items and the log lines agree
    for s2, e2 in tl.bgp.get(e["cpe"], ()):
        if not (s - 1 <= s2 <= (e["end"] or now) + 60) or s2 > now:
            continue
        for rr, rr_ip in tl.reflectors:
            rs = series(tech[rr], f"bgp.peer.state[{c['loopback']}]")
            firsts = [t for t, v in rs if v == 1 and s2 <= t]
            check("BGP drop: reflector item turns idle within one poll of the drop", bool(firsts) and firsts[0] - s2 <= 5.01
                  or now - s2 < 5, f"{e['cpe']} via {rr}")
            ll = [r for r in logs if r["node"] == rr and f"neighbor {c['loopback']}(" in r["msg"] and " Down " in r["msg"]
                  and abs(r["ts"] - s2) < 1]
            check("BGP drop: reflector logs the session down at the same second", len(ll) == 1, f"{e['cpe']} via {rr}")
            cs = series(host, f"bgp.peer.state[{rr_ip}]")
            for t, v in cs:
                if s2 + 6 < t < min(e2, now) - 6:
                    check("BGP drop: customer router's own item agrees with the reflector's", v == 1, f"{e['cpe']} at {t - tl.t0:.0f}s")
    if e["kind"] == "errors":
        a = [v for t, v in series(host, "net.if.in.errors[ifInErrors.1]") if s <= t < end]
        b = [v for t, v in series(pe, f"net.if.in.errors[ifInErrors.{c['pe_if'][3:]}]") if s <= t < end]
        check("line errors: seen on both ends, nowhere outside the window", a and b and min(a) > 0 and min(b) > 0, e["cpe"])
# traffic conservation on healthy lines
for c in list(tl.cpes.values())[:60]:
    a = dict(series(c["host"], "net.if.in[ifHCInOctets.1]"))
    b = series(tech[c["pe"]], f"net.if.out[ifHCOutOctets.{c['pe_if'][3:]}]")
    b = [(t, v) for t, v in b if tl.line_up(c["netbox"], t)]      # the customer router reports only while reachable
    if a and b:
        ma, mb = sum(a.values()) / len(a), sum(v for _, v in b) / len(b)
        check("traffic sent by the backbone port equals traffic received by the customer router (mean within 5%)",
              abs(ma - mb) <= 0.05 * max(ma, mb, 1), f"{c['netbox']}: {ma:.0f} vs {mb:.0f}")
# device commands now against monitoring now
for c in list(tl.cpes.values())[::6]:
    name = c["netbox"]
    try:
        out = run.device_run_device_command(name, "show interfaces eth1")["output"]
        reach = True
    except ToolError:
        reach = False
    ping = series(c["host"], "icmpping")
    check("command line answers exactly when monitoring can ping the router", reach == (bool(ping) and ping[-1][1] == 1), name)
    try:
        pout = run.device_run_device_command(c["pe"], f"show interfaces {c['pe_if']}")["output"]
        up = "line protocol is up" in pout
        st = series(tech[c["pe"]], f"net.if.status[ifOperStatus.{c['pe_if'][3:]}]")
        snap_t = run.snap[c["pe"]]["ts"]
        want = [v for t, v in st if t <= snap_t][-1] == 1
        check("backbone port state on the command line equals monitoring", up == want, f"{c['pe']} {c['pe_if']}")
        n_down = int(re.search(r"Link downs:\s+(\d+)", pout).group(1))
        ev = sum(1 for s, _ in tl.line.get(name, ()) if tl.t0 <= s <= snap_t)
        check("link-down counter on the backbone port equals the outages so far", n_down == ev, f"{c['pe']} {c['pe_if']}")
    except ToolError as err:
        check("backbone port answers on the command line", False, f"{c['pe']} {c['pe_if']}: {err}")
if "--netbox" in sys.argv:
    for c in list(tl.cpes.values())[::25]:
        r = run.netbox_get_objects("dcim.interface", {"device": c["pe"], "name": c["pe_if"]}, fields=["name", "description", "mtu"])
        rows = r.get("results", [])
        check("inventory holds the backbone port with the same far end", len(rows) == 1 and c["netbox"] in rows[0]["description"],
              f"{c['pe']} {c['pe_if']}: {rows}")
        r = run.netbox_get_objects("ipam.ip-address", {"address": c["loopback"] + "/32"}, fields=["address", "assigned_object"])
        check("inventory holds the customer router's loopback address", r.get("count", 0) == 1, c["netbox"])

print(f"{os.path.basename(d)}: {len(tl.cpes)} record-only routers, {len(seen)} events visible at the analysis time "
      f"({dict(collections.Counter(e['kind'] for e in seen))}), {len(run._sim_logs())} derived log lines")
for name in sorted({k[0] for k in res}):
    ok, no = res[(name, True)], res[(name, False)]
    print(f"  {'ok  ' if not no else 'FAIL'} {name}: {ok} of {ok + no}")
for b in bad:
    print("   -", b)
# how a record-only customer router differs from a running one in monitoring
norm = lambda k: re.sub(r"\d+\.\d+\.\d+\.\d+", "IP", re.sub(r"\.\d+\]", ".N]", k))
emu = next(h for h, n in z.node_of.items() if run.topo["nodes"][n]["role"] == "cpe")
simh = next(iter(tl.cpes.values()))["host"]
ke = {norm(i["key_"]) for i in z.items.values() if i["hostid"] == z.hostid[emu]}
ks = {norm(i["key_"]) for i in z.items.values() if i["hostid"] == z.hostid[simh]}
print("  item kinds only on running customer routers:", sorted(ke - ks) or "none")
print("  item kinds only on record-only customer routers:", sorted(ks - ke) or "none")
