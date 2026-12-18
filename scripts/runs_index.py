#!/usr/bin/env python3
"""Write runs/README.md: one line per recorded run that is in the repository.

  scripts/runs_index.py
"""
import collections
import glob
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tracked = collections.Counter(p.split("/")[1] for p in subprocess.run(
    ["git", "ls-files", "runs"], cwd=ROOT, capture_output=True, text=True).stdout.split())
used = collections.defaultdict(set)
for p in glob.glob(f"{ROOT}/experiments/*.sessions.json"):
    for dirs in json.load(open(p))["cells"].values():
        for d in dirs:
            used[os.path.relpath(d, ROOT).split("/")[1]].add(os.path.basename(p).split(".")[0])
rows = []
for run in sorted(tracked):
    gt_path = f"{ROOT}/runs/{run}/ground_truth.json"
    if not os.path.exists(gt_path):
        continue
    gt = json.load(open(gt_path))
    sc = gt.get("scenario", {})
    incs = gt.get("incidents") or []
    sessions = len([d for d in glob.glob(f"{ROOT}/runs/{run}/agent/*") if os.path.exists(d + "/judge.json") or os.path.exists(d + "/grade.json")])
    what = ", ".join(i["name"] for i in incs) if incs else (sc.get("replicates") or "; ".join(f["type"] for f in gt.get("faults", []) if not f.get("background"))[:60] or "no fault")
    if isinstance(what, dict):
        what = what.get("case") or what.get("source") or "replicated incident"
    tele = os.path.isdir(f"{ROOT}/runs/{run}/telemetry") and any(tracked_file.startswith(f"runs/{run}/telemetry/") for tracked_file in
                                                                  subprocess.run(["git", "ls-files", f"runs/{run}/telemetry"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    rows.append((run, sc.get("name", ""), len(gt.get("topology", {}).get("nodes", {})), str(what)[:90], sessions,
                 "yes" if tele else "no", ", ".join(sorted(used.get(run, []))) or ""))
out = ["# runs", "",
       "Recorded runs. Each directory holds the ground truth (`ground_truth.json`), the lab files, device snapshots at ticket",
       "time, telemetry, and under `agent/` one directory per agent session (tool calls, transcript, diagnosis, judgement).",
       "Telemetry of the largest runs is not in the repository; those need re-recording before agents can replay them.",
       "", "Start with `binc-b` (six incidents on the 17-node backbone) and `bexp-detour1` (the detour experiment).", "",
       "| Run | Scenario | Nodes | Incidents or faults | Judged sessions | Telemetry in repo | Used by experiment |", "|---|---|---|---|---|---|---|"]
out += [f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in rows]
out += ["", "Prefixes: `b…` research backbone, `case01`/`case03` the two SD-WAN cases, `mtu`/`bh` constructed SD-WAN incidents,",
        "`bmulti` the multipoint discovery lab (records only), `bcal` calibration, `smoke`/`faultdemo` early checks.", ""]
open(f"{ROOT}/runs/README.md", "w").write("\n".join(out))
print(f"runs/README.md: {len(rows)} runs")
