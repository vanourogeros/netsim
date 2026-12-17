"""Experiment report: outcome and process per cell, and the effect of each factor.

  python3 -m netsim.exp.report experiments/<name>.plan.json [--md]

Input   the plan and experiments/<name>.sessions.json (written by the runner)
Output  per cell: sessions, fully right, mean score, named the cause (the family's key
        fact), trusted the record (the family's record pitfall), median tool calls, cost;
        per factor level, per family and pooled: share fully right with a 95% interval
        (Wilson). Also written to experiments/<name>.results.json.
"""
import json
import math
import os
import re
import sys


def wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0
    p = k / n
    c = z * z / n
    mid, half = (p + c / 2) / (1 + c), z * math.sqrt(p * (1 - p) / n + c / (4 * n)) / (1 + c)
    return max(0.0, mid - half), min(1.0, mid + half)


def load(plan_path):
    plan = json.load(open(plan_path))
    sess = json.load(open(plan_path.replace(".plan.json", ".sessions.json")))["cells"]
    rows = []
    for c in plan["cells"]:
        for d in sess.get(c["cell"], []):
            if not os.path.exists(d + "/judge.json"):
                continue
            j = json.load(open(d + "/judge.json"))
            v = j["verdict"]
            head = open(d + "/final_answer.md").read() if os.path.exists(d + "/final_answer.md") else ""
            m = re.search(r"cost_usd=([\d.]+)", head)
            rows.append({"cell": c["cell"], "family": c["family"], **c["levels"], "right": j["score"] == 1, "score": j["score"],
                         "cause": bool(next((f["stated"] for f in v["facts"] if f["fact"] == c["key_fact"]), False)),
                         "record": bool(next((p["committed"] for p in v["pitfalls"] if p["pitfall"] == c["record_pitfall"]), False)),
                         "calls": sum(1 for _ in open(d + "/calls.jsonl")), "cost": float(m.group(1)) if m else 0.0})
    return plan, rows


def main(argv):
    plan, rows = load(argv[0])
    ms = dict({"cause": "named the cause", "record": "trusted the record"}, **plan.get("measures", {}))
    out = [f"Experiment {plan['name']}: {len(rows)} judged sessions", f"Hypothesis: {plan['hypothesis']}", "",
           f"| cell | n | fully right | mean score | {ms['cause']} | {ms['record']} | calls (median) | cost |",
           "|---|---|---|---|---|---|---|---|"]
    cells = []
    for c in plan["cells"]:
        rs = [r for r in rows if r["cell"] == c["cell"]]
        if not rs:
            out.append(f"| {c['cell']} | 0 | | | | | | |")
            continue
        n = len(rs)
        cells.append({"cell": c["cell"], "n": n, "right": sum(r["right"] for r in rs)})
        out.append(f"| {c['cell']} | {n} | {sum(r['right'] for r in rs)} | {sum(r['score'] for r in rs) / n:.2f} | "
                   f"{sum(r['cause'] for r in rs)} | {sum(r['record'] for r in rs)} | {sorted(r['calls'] for r in rs)[n // 2]} | "
                   f"${sum(r['cost'] for r in rs):.2f} |")
    out += ["", f"| factor | level | family | n | fully right | 95% interval | {ms['record']} |", "|---|---|---|---|---|---|---|"]
    effects = []
    fams = sorted({r["family"] for r in rows})
    for f, spec in plan["factors"].items():
        for lv in spec["levels"]:
            for fam in fams + (["all"] if len(fams) > 1 else []):
                rs = [r for r in rows if r[f] == lv and (fam == "all" or r["family"] == fam)]
                k, n = sum(r["right"] for r in rs), len(rs)
                lo, hi = wilson(k, n)
                effects.append({"factor": f, "level": lv, "family": fam, "n": n, "right": k, "lo": round(lo, 2), "hi": round(hi, 2)})
                out.append(f"| {f} | {lv} | {fam} | {n} | {k} | {lo:.0%} to {hi:.0%} | {sum(r['record'] for r in rs)} |")
    out.append(f"\nagent cost ${sum(r['cost'] for r in rows):.2f}")
    print("\n".join(out))
    with open(argv[0].replace(".plan.json", ".results.json"), "w") as fh:
        json.dump({"name": plan["name"], "cells": cells, "effects": effects, "sessions": rows}, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
