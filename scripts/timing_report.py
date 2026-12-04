#!/usr/bin/env python3
"""Time and cost of every stage for one or more runs.

  scripts/timing_report.py runs/<id> [runs/<id> ...] [--sessions PREFIX]

Lab stages (from ground_truth.json timestamps):
  create     containerlab deploy (containers and links)
  converge   boot scripts + routing convergence until all hosts reach each other
  run        traffic start to traffic stop (the recorded incident window)
  teardown   collectors flush + lab destroy
Simulated surroundings: time to build the generator and to answer typical queries.
Agent sessions: wall-clock time, tool calls, characters read, cost (agent + judge), score.
"""
import glob
import json
import os
import re
import statistics as st
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

args = sys.argv[1:]
prefix = ""
if "--sessions" in args:
    i = args.index("--sessions")
    prefix = args[i + 1]
    del args[i:i + 2]

print("| run | nodes | create | converge | run | teardown | total lab |")
print("|---|---|---|---|---|---|---|")
for run in args:
    gt = json.load(open(f"{run}/ground_truth.json"))
    t = gt["timestamps"]
    if "traffic_start" not in t:
        print(f"| {os.path.basename(run)} | {len(gt['topology']['nodes'])} | failed before traffic | | | | |")
        continue
    row = (t["deploy_done"] - t["deploy_start"], t["traffic_start"] - t["deploy_done"],
           t["traffic_stop"] - t["traffic_start"], t["end"] - t["traffic_stop"], t["end"] - t["created"])
    print(f"| {os.path.basename(run)} | {len(gt['topology']['nodes'])} | " + " | ".join(f"{x:.0f} s" for x in row) + " |")

print("\n| run | simulated gateways | build generator | list devices | all tunnel statuses now | warnings, last hour |")
print("|---|---|---|---|---|---|")
for run in args:
    try:
        from netsim.sim.hybrid import HybridRun
        t0 = time.time(); r = HybridRun(run, profile=["prod", "estate"]); t1 = time.time()
        r.list_devices(limit=1000); t2 = time.time()
        r.query_metrics("tunnel_status", latest_only=True, limit=1000); t3 = time.time()
        r.query_logs(start="now-1h", max_severity=4, limit=200); t4 = time.time()
        print(f"| {os.path.basename(run)} | {len(r.estate.devices)} | {t1 - t0:.2f} s | {t2 - t1:.2f} s | {t3 - t2:.2f} s | {t4 - t3:.2f} s |")
    except Exception as e:
        print(f"| {os.path.basename(run)} | n/a ({type(e).__name__}) | | | | |")

print("\n| run | setting | n | fully right | time (median, range) | tool calls (median, range) | read (median) | cost per session | total cost |")
print("|---|---|---|---|---|---|---|---|---|")
grand = 0.0
for run in args:
    groups = {}
    for d in sorted(glob.glob(f"{run}/agent/{prefix}*")):
        if not os.path.exists(d + "/final_answer.md") or not os.path.exists(d + "/calls.jsonl"):
            continue
        head = open(d + "/final_answer.md").readline()
        m, c = re.search(r"duration_ms=(\d+)", head), re.search(r"cost_usd=([\d.]+)", head)
        if not m or not c:
            continue
        calls = [json.loads(l) for l in open(d + "/calls.jsonl")]
        j = json.load(open(d + "/judge.json")) if os.path.exists(d + "/judge.json") else None
        g = json.load(open(d + "/grade.json")) if os.path.exists(d + "/grade.json") else None
        score = j["score"] if j else (g["grade"]["score"] if g else None)
        cost = float(c.group(1)) + ((j or {}).get("judge_cost_usd") or 0)
        key = re.sub(r"-r\d+$", "", os.path.basename(d))
        groups.setdefault(key, []).append((int(m.group(1)) / 1000, len(calls), sum(x["result_chars"] for x in calls), cost, score))
    for key, rs in groups.items():
        tm, cl = [r[0] for r in rs], [r[1] for r in rs]
        tot = sum(r[3] for r in rs)
        grand += tot
        print(f"| {os.path.basename(run)} | {key} | {len(rs)} | {sum(1 for r in rs if r[4] == 1.0)} | "
              f"{st.median(tm):.0f} s ({min(tm):.0f}-{max(tm):.0f}) | {st.median(cl):.0f} ({min(cl)}-{max(cl)}) | "
              f"{st.median(r[2] for r in rs) / 1000:.0f}k chars | ${tot / len(rs):.2f} | ${tot:.2f} |")
print(f"\nagent and judge cost in this report: ${grand:.2f}")
