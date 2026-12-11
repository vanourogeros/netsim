#!/usr/bin/env python3
"""Measure, on emulated runs, how long routing sessions take to follow a line or a
router going down and coming back, and write the ranges the record-only model
uses (netsim/sim/protocol_delays.json).

  scripts/calibrate_protocols.py runs/<id> [runs/<id> ...] [--write]

Sources: link_down and node_down faults. For every router that lost its only
IS-IS adjacency (a single-homed customer router), the delay from the fault to
its BGP sessions dropping (from the routers' own log lines, to the second) and
from the repair to IS-IS and BGP being back. Metrics are polled every 5 s, so
recovery delays are known to within one poll; log lines give exact times.
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
obs = collections.defaultdict(list)
for d in [a for a in sys.argv[1:] if not a.startswith("--")]:
    gt = json.load(open(f"{d}/ground_truth.json"))
    nodes = gt["topology"]["nodes"]
    logs = [json.loads(l) for l in open(f"{d}/telemetry/syslog.jsonl")]
    for f in gt["faults"]:
        if f["type"] not in ("link_down", "node_down") or not f.get("t_reverted"):
            continue
        tgt = f["target"].split(":")[0]
        down, up = f["t_applied"], f["t_reverted"]
        for name, n in nodes.items():
            if n["role"] != "cpe":
                continue
            ups = [i for i in n["interfaces"].values() if i.get("isis")]
            if len(ups) != 1:
                continue                      # only single-homed routers: their sessions depend on one line
            if f["type"] == "node_down" and tgt not in (name, ups[0]["peer"]):
                continue
            if f["type"] == "link_down" and (ups[0]["peer"] != tgt or ups[0]["peer_if"] != f["target"].split(":")[1]):
                continue
            # the reflectors' own log lines about this router's sessions, and the far end's adjacency lines
            tag = f"neighbor {n['loopback']}("
            rr = [r for r in logs if r["program"] == "bgpd" and tag in r["msg"] and r["node"] != name]
            hold = [r["ts"] - down for r in rr if " Down " in r["msg"] and down <= r["ts"] < up + 15]
            back = [r["ts"] - up for r in rr if r["msg"].endswith(" Up") and up <= r["ts"] < up + 200]
            igp = [r["ts"] - up for r in logs if r["node"] == ups[0]["peer"] and r["program"] == "isisd"
                   and f"Adjacency to {name} " in r["msg"] and "to Up" in r["msg"] and up <= r["ts"] < up + 200]
            kind = "restart" if f["type"] == "node_down" else "line"
            own = tgt == name                       # the customer router itself restarted
            if hold and own:
                obs["restart_bgp_down"].append(min(hold))
                if back:
                    obs["restart_bgp_up"].append(min(back))
            elif hold:
                obs["bgp_hold"].append(min(hold))    # from the line going down to the session dropping
                if back and kind == "line":
                    # after a drop the session is retried on a timer; it returns at the later of
                    # "line back + follow" and "drop + retry"
                    if up - down > min(hold) + 40:
                        obs["bgp_follow"].append(min(back))
                    else:
                        obs["bgp_retry"].append(up + min(back) - (down + min(hold)))
                elif back:
                    obs["restart_bgp_up"].append(min(back))
            if igp:
                obs["igp_up"].append(min(igp))
            print(f"{os.path.basename(d)} {f['type']} {f['target']} for {up - down:.0f}s: {name}",
                  f"bgp down +{min(hold):.1f}s" if hold else "bgp kept",
                  f"| igp back +{min(igp):.1f}s" if igp else "", f"| bgp back +{min(back):.1f}s" if hold and back else "")
            if not hold:
                obs["survived_s"].append(up - down)
out = {k: [round(min(v) * 0.9, 1), round(max(v) * 1.1, 1)] for k, v in obs.items() if k != "survived_s"}
if obs.get("survived_s"):
    out["survives_below_s"] = max(obs["survived_s"])
print("measured ranges (min -10%, max +10%):", out, "| samples:", {k: len(v) for k, v in obs.items()})
if "--write" in sys.argv and out:
    with open(f"{ROOT}/netsim/sim/protocol_delays.json", "w") as f:
        json.dump(dict(out, _source=[os.path.basename(a) for a in sys.argv[1:] if not a.startswith("--")]), f, indent=1)
    print("written netsim/sim/protocol_delays.json")
