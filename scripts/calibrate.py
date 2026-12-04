#!/usr/bin/env python3
"""Sim-to-real check of the observation surface for one replayed incident:
is each piece of evidence present in Otto's real trace also present in what our
tools return for the replay, and vice versa?

  scripts/calibrate.py scenarios/calibration/case01.json runs/<id>

A row is OK when both sides agree (both present or both absent). "EXTRA" means
our replay shows evidence Otto did not have (a potential shortcut); "MISSING"
means Otto had evidence our replay cannot show (missing realism).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from netsim.agent.tools import Run, ToolError   # noqa: E402

spec = json.load(open(sys.argv[1]))
run = Run(sys.argv[2], profile=[spec.get("profile", "prod")])
tdir = os.path.join(ROOT, "data/otto/traces/otto_traces_anonymized", spec["case"])
rows = [json.loads(l) for l in open(os.path.join(tdir, "trace.jsonl"))]
trace = open(os.path.join(tdir, "trace.jsonl")).read().lower().replace('\\"', '"')
otto_chars = sum(len(json.dumps(r.get("output", ""))) for r in rows)
print(f"Otto trace: {len(rows)} entries, {otto_chars // 1000}k characters of tool output")
print("| evidence | Otto's trace | our replay | |")
print("|---|---|---|---|")
bad = 0
for it in spec["items"]:
    o = bool(re.search(it["otto"], trace, re.S))
    try:
        res = json.dumps(getattr(run, it["ours"]["tool"])(**it["ours"]["args"])).lower()
        u = bool(re.search(it["ours"]["pattern"], res))
    except ToolError:
        u = False
    tag = "ok" if o == u else ("EXTRA" if u else "MISSING")
    bad += tag != "ok"
    print(f"| {it['name']} | {'yes' if o else 'no'} | {'yes' if u else 'no'} | {tag} |")
print(f"\n{bad} of {len(spec['items'])} items differ")
