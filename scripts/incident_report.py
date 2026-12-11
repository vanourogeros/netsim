#!/usr/bin/env python3
"""Check a multi-incident run: for every incident, were its faults applied and
reverted, what did the network show when the ticket was picked up, and had
the network recovered before the next incident began?

  scripts/incident_report.py runs/<id>
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from netsim.agent.tools import Run   # noqa: E402

d = sys.argv[1]
gt = json.load(open(f"{d}/ground_truth.json"))
t0 = gt["timestamps"]["traffic_start"]
probes = [json.loads(l) for l in open(f"{d}/telemetry/probes.jsonl")]
print(f"{os.path.basename(d)}: {len(gt['topology']['nodes'])} nodes, {len(gt['incidents'])} incidents, "
      f"lab total {gt['timestamps']['end'] - gt['timestamps']['created']:.0f} s "
      f"(create+converge {t0 - gt['timestamps']['created']:.0f} s)")


def loss(a, b):
    by = collections.defaultdict(lambda: [0, 0])
    for p in probes:
        if a <= p["ts"] - t0 < b:
            by[(p["src"], p["dst"])][0] += not p["ok"]
            by[(p["src"], p["dst"])][1] += 1
    bad = {k: v for k, v in by.items() if v[0]}
    hosts = collections.Counter(h for k in bad for h in k)
    return len(bad), len(by), [h for h, _ in hosts.most_common(2)]


for inc in gt["incidents"]:
    fs = [gt["faults"][i] for i in inc["fault_indexes"]]
    ok = all(f.get("apply_ok") for f in fs)
    rev = all(f.get("revert_ok", True) for f in fs)
    nb, tot, hs = loss(inc["analysis_at_s"] - 20, inc["analysis_at_s"])
    nb2, tot2, _ = loss(inc["t_end_s"] + 25, inc["t_end_s"] + 43)
    run = Run(d, incident=inc["index"], profile=["prod", "belnet"])
    z = run._zbx()
    opened = [e["name"] for e in z.events if e["value"] == "1"
              and t0 + inc["t_start_s"] <= int(e["clock"]) <= t0 + inc["analysis_at_s"]
              and e["hosts"][0]["hostid"] < "20000"]
    print(f"\n[{inc['index']}] {inc['name']}: window {inc['t_start_s']}-{inc['t_end_s']} s, ticket picked up at "
          f"{inc['analysis_at_s']} s; faults applied {'ok' if ok else 'FAILED'}, reverted {'ok' if rev else 'FAILED'}")
    print(f"    at analysis: {nb} of {tot} host pairs losing small probes" + (f" (mostly {', '.join(hs)})" if hs else ""))
    print(f"    alarms opened in the window: {len(opened)}" + (f", e.g. {opened[0][:90]}" if opened else ""))
    print(f"    after the incident: {nb2} of {tot2} host pairs still losing probes" + ("  <-- not recovered" if nb2 else ""))
