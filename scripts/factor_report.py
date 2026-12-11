#!/usr/bin/env python3
"""Outcome and process measures per cell of a factor experiment.

  scripts/factor_report.py runs/<id> <session-prefix>      # sessions named <prefix><cell>-rK

Outcome: fully right, mean score. Process, from the judge's per-item verdicts and the
tool calls: did the answer state rubric fact F (--fact, default 3), did it commit pitfall P
(--pitfall, default 2), and did the agent query anything matching --looked (a regular
expression over tool arguments), i.e. did it look where the decisive evidence is.
"""
import collections
import glob
import json
import os
import re
import sys

d, prefix = sys.argv[1], sys.argv[2]
opt = lambda k, dflt: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dflt
fact, pit, looked = int(opt("--fact", 3)), int(opt("--pitfall", 2)), re.compile(opt("--looked", "discard"), re.I)
cells = collections.defaultdict(list)
for s in sorted(glob.glob(f"{d}/agent/{prefix}*")):
    if not os.path.exists(s + "/judge.json"):
        continue
    j = json.load(open(s + "/judge.json"))
    v = j["verdict"]
    calls = [json.loads(l) for l in open(s + "/calls.jsonl")]
    h = open(s + "/final_answer.md").read()
    m = re.search(r"cost_usd=([\d.]+)", h)
    cells[os.path.basename(s)[len(prefix):].rsplit("-r", 1)[0]].append({
        "score": j["score"], "fact": next((f["stated"] for f in v["facts"] if f["fact"] == fact), None),
        "pit": next((p["committed"] for p in v["pitfalls"] if p["pitfall"] == pit), None),
        "looked": any(looked.search(json.dumps(c["args"])) for c in calls), "calls": len(calls),
        "cost": float(m.group(1)) if m else 0})
print(f"| cell | n | fully right | mean score | states fact {fact} | commits pitfall {pit} | looked | calls (median) | cost |")
print("|---|---|---|---|---|---|---|---|---|")
tot = 0
for cell, rs in sorted(cells.items()):
    n = len(rs)
    tot += sum(r["cost"] for r in rs)
    print(f"| {cell} | {n} | {sum(r['score'] == 1 for r in rs)} | {sum(r['score'] for r in rs) / n:.2f} | "
          f"{sum(bool(r['fact']) for r in rs)} | {sum(bool(r['pit']) for r in rs)} | {sum(r['looked'] for r in rs)} | "
          f"{sorted(r['calls'] for r in rs)[n // 2]} | ${sum(r['cost'] for r in rs):.2f} |")
print(f"agent cost ${tot:.2f}")
