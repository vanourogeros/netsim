#!/usr/bin/env python3
"""Print a compact timeline of a run: faults, HA roles, OSPF neighbour states,
route totals, daemon liveness and host-to-host probe loss, in 10 s bins.

  scripts/timeline.py runs/<id> [node ...]
"""
import collections
import json
import sys

d = sys.argv[1]
only = set(sys.argv[2:])
gt = json.load(open(f"{d}/ground_truth.json"))
t0 = gt["timestamps"]["traffic_start"]
L = lambda p: [json.loads(l) for l in open(f"{d}/{p}")]
print("faults:")
for f in gt["faults"]:
    if f.get("background"):
        continue
    ta = f.get("t_applied")
    tr = f.get("t_reverted")
    print(f"  {f['index']} {f['type']:18s} {f['target']:14s} applied {ta - t0 if ta else float('nan'):6.1f}"
          f" reverted {(tr - t0) if tr else '-':>6}  ok={f.get('apply_ok')}")
nb = sum(1 for f in gt["faults"] if f.get("background"))
if nb:
    print(f"  (+ {nb} background faults)")
if gt["scenario"].get("ticket"):
    print(f"ticket at {gt['scenario']['ticket']['at_s']} s: {gt['scenario']['ticket']['subject']}")
B = 10
state = collections.defaultdict(dict)        # bin -> key -> value
for m in L("telemetry/metrics.jsonl"):
    if only and m["node"] not in only:
        continue
    b = int((m["ts"] - t0) // B) * B
    lab = m["labels"]
    if m["name"] == "ha_state":
        state[b][(m["node"], "ha")] = lab["state"]
    elif m["name"] == "ospf_neighbor":
        state[b][(m["node"], "nbr " + (lab.get("peer_host") or lab["neighbor_id"]))] = lab["state"]
    elif m["name"] == "ospf_neighbors_total" and m["value"] == 0:
        state[b][(m["node"], "nbrs")] = "none"
    elif m["name"] == "route_total" and lab["proto"] == "ospf":
        state[b][(m["node"], f"ospf {lab['table']}")] = int(m["value"])
    elif m["name"] == "daemon_up" and m["value"] == 0:
        state[b][(m["node"], lab["daemon"])] = "DEAD"
loss = collections.defaultdict(lambda: [0, 0])
for p in L("telemetry/probes.jsonl"):
    b = int((p["ts"] - t0) // B) * B
    loss[(b, p["src"], p["dst"])][0] += not p["ok"]
    loss[(b, p["src"], p["dst"])][1] += 1
for b in sorted(state):
    if b < -10:
        continue
    print(f"--- t={b:4d}s")
    by = collections.defaultdict(list)
    for (n, k), v in sorted(state[b].items()):
        by[n].append(f"{k}={v}")
    for n in sorted(by):
        print(f"  {n:7s} " + "  ".join(by[n]))
    bad = sorted(f"{s}>{t} {l}/{c}" for (bb, s, t), (l, c) in loss.items() if bb == b and l)
    if bad:
        print("  probe loss: " + ", ".join(bad))
