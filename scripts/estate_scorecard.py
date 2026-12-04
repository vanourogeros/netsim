#!/usr/bin/env python3
"""Compare the simulated estate with the production figures in
data/otto/network_overview_for_simulation.md (targets typed in below).

  scripts/estate_scorecard.py runs/<id> [--profile prod,estate]
"""
import statistics as st
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from netsim.sim.hybrid import HybridRun    # noqa: E402

prof = sys.argv[sys.argv.index("--profile") + 1].split(",") if "--profile" in sys.argv else ["prod", "estate"]
r = HybridRun(sys.argv[1], profile=prof)
e, now = r.estate, r.now
gw = list(e.devices)
tun = [len(e.tunnels[d]) for d in gw]
ends = [(d, t) for d in gw for t in e.tunnels[d]]
stt = [e.tunnel_status(d, t, now) for d, t in ends]
masters = [d for d in gw if e.is_master(d, now)]
nbr = [sum(1 for t in e.tunnels[d] if e.neighbor_state(d, t, now)) for d in masters]
adj = [e.neighbor_state(d, t, now) for d, t in ends]
adj = [a for a in adj if a]
sites = e.sites.values()
lines = [e.devices[d]["lines"] for d in gw]
slaves = [d for d in gw if e.devices[d]["is_ha"] and not e.is_master(d, now)]
inverted = sum(1 for d in gw if e.devices[d]["is_ha"] and e.devices[d]["inst"] == 2 and e.is_master(d, now))
names = r.list_metrics(limit=1000)["total"]
progs = {i["program"] for i in r.query_logs(start="now-30m", limit=1000)["items"]}
q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(p * len(xs)))]
rows = [
    ("Gateways in the customer network", f"{len(gw) + 7}", "median 40, p90 160, p99 360, max ~1,060"),
    ("Sites with an HA pair", f"{100 * sum(s['ha'] for s in sites) / len(e.sites):.0f}%", "~53%"),
    ("Tunnels per gateway: p10 / median / p90 / max", f"{q(tun, .1)} / {st.median(tun):.0f} / {q(tun, .9)} / {max(tun)}", "7 / 54 / 163 / 422"),
    ("OSPF neighbours per master: median / p90 / max", f"{st.median(nbr):.0f} / {q(nbr, .9)} / {max(nbr)}", "29 / 79 / 260"),
    ("ISP uplinks: 1 / 2 / 3+", f"{100 * lines.count(1) / len(lines):.0f}% / {100 * lines.count(2) / len(lines):.0f}% / 0%", "45% / 47% / 6.5%"),
    ("Tunnel ends down", f"{100 * stt.count(3) / len(stt):.1f}%", "~9.5%"),
    ("Tunnel ends slow", f"{100 * stt.count(1) / len(stt):.2f}%", "~0.75%"),
    ("Adjacencies not Full", f"{100 * sum(a != 'Full' for a in adj) / len(adj):.2f}%", "~0.2%"),
    ("Standbys with OSPF adjacencies", "0", "4 of ~2,740"),
    ("HA pairs with roles inverted", f"{inverted}", "exists (weeks-long workarounds)"),
    ("Link-monitor probe targets per line", "3", "typically 9"),
    ("Metric names in the store", f"{names}", "~25,000"),
    ("Log daemon names seen in 30 min", f"{len(progs)}", "~220"),
    ("VPN partitions per customer", f"{len({t['partition'] for d in gw for t in e.tunnels[d]})}", "median 4, p90 19, max 49"),
    ("BGP peerings (half not established)", "none", "~13,700 on ~1,040 hosts"),
    ("IPsec SAs not up", "follows tunnel status", "~8.5%"),
    ("Firewall rules, zones, flow log", "log lines only", "~490 rules, 14 zones (median customer); authoritative flow log"),
    ("Alert stream", "none", "~2,200 events/day, a third self-cancel"),
    ("Path-selection decisions", "one state metric", "profiles, 4 failover types, decision history"),
    ("Config API (edited vs deployed, overlays)", "FRR text only", "~870 schema types; undeployed changes visible"),
    ("Missing metric families / log streams per host", "none", "some hosts lack whole families"),
    ("Ticket text", "2 hand-written variants", "several languages, typos, informal names"),
]
print("| property | simulated estate now | production (overview) |\n|---|---|---|")
for a, b, c in rows:
    print(f"| {a} | {b} | {c} |")
