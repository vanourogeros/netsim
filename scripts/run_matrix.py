#!/usr/bin/env python3
"""Run troubleshooting agents over a matrix of (run, tool profile, playbook) cells,
several repeats each, and summarise the grades.

  scripts/run_matrix.py results/matrix1.json [--parallel 3] [--dry-run]
  scripts/run_matrix.py results/matrix1.json --summary-only

Matrix file:
  {"model": "sonnet", "repeats": 3, "budget_usd": 50,
   "cells": [{"name": "c01-base-rich", "case": "case01", "run": "runs/case01-d",
              "profile": "", "playbook": null}, ...]}

Sessions are named <cell>-r<k> and skipped when already graded, so the matrix can
be resumed. The rubric is taken from the scenario file (scenarios/<name>.json),
so a variant run is graded with its incident's current rubric. Writes
<matrix>.results.jsonl and <matrix>.summary.md.
"""
import argparse
import collections
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def session_dir(cell, k):
    return os.path.join(ROOT, cell["run"], "agent", f"{cell['name']}-r{k}")


def cost_of(sdir):
    try:
        head = open(os.path.join(sdir, "final_answer.md")).readline()
    except OSError:
        return 0.0
    m = re.search(r"cost_usd=([\d.]+)", head)
    return float(m.group(1)) if m else 0.0


def rubric_file(cell):
    gt = json.load(open(os.path.join(ROOT, cell["run"], "ground_truth.json")))
    name = gt["scenario"].get("variant_of") or gt["scenario"]["name"]
    return os.path.join(ROOT, "scenarios", f"{name}.json")


def run_ready(cell):
    try:
        gt = json.load(open(os.path.join(ROOT, cell["run"], "ground_truth.json")))
    except OSError:
        return False
    return gt.get("status") == "complete" and os.path.isdir(os.path.join(ROOT, cell["run"], "snapshots"))


def run_one(m, cell, k):
    sdir = session_dir(cell, k)
    if os.path.exists(os.path.join(sdir, "grade.json")):
        return "skipped"
    if not run_ready(cell):
        return "run not ready"
    env = dict(os.environ, PROFILE=cell.get("profile") or "", TICKET=cell.get("ticket") or "")
    if cell.get("playbook"):
        env["PLAYBOOK"] = cell["playbook"]
    else:
        env.pop("PLAYBOOK", None)
    subprocess.run([os.path.join(ROOT, "scripts", "run_agent.sh"), cell["run"], m["model"],
                    f"{cell['name']}-r{k}"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=1800)
    # regrade with the incident's current rubric
    subprocess.run([sys.executable, "-m", "netsim.agent.grade", cell["run"], f"{cell['name']}-r{k}",
                    "--rubric", rubric_file(cell)], cwd=ROOT, capture_output=True, text=True)
    return "ran"


def summarise(m, path):
    rows = []
    for cell in m["cells"]:
        for k in range(1, m["repeats"] + 1):
            sdir = session_dir(cell, k)
            g = os.path.join(sdir, "grade.json")
            if not os.path.exists(g):
                continue
            res = json.load(open(g))
            rows.append({"cell": cell["name"], "case": cell.get("case"), "repeat": k, "run": cell["run"],
                         "profile": cell.get("profile") or "rich", "playbook": bool(cell.get("playbook")),
                         "ticket": cell.get("ticket") or "original",
                         **res["grade"], "tool_calls": res["effort"]["tool_calls"],
                         "result_chars": res["effort"]["result_chars"],
                         "truncated": res["effort"]["truncated_results"],
                         "submitted_status": res["submitted"]["status"], "causes": res["submitted"]["causes"],
                         "cost_usd": cost_of(sdir)})
    with open(path + ".results.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    by = collections.defaultdict(list)
    for r in rows:
        by[r["cell"]].append(r)
    lines = ["| cell | n | score (mean) | full solves | status right | cause recall | calls | cost |",
             "|---|---|---|---|---|---|---|---|"]
    for cell in m["cells"]:
        rs = by.get(cell["name"], [])
        if not rs:
            continue
        mean = lambda k: sum(r[k] for r in rs) / len(rs)
        lines.append(f"| {cell['name']} | {len(rs)} | {mean('score'):.2f} | "
                     f"{sum(r['score'] == 1.0 for r in rs)}/{len(rs)} | {mean('status'):.2f} | "
                     f"{mean('cause_recall'):.2f} | {mean('tool_calls'):.0f} | ${sum(r['cost_usd'] for r in rs):.2f} |")
    total = sum(r["cost_usd"] for r in rows)
    lines.append(f"\n{len(rows)} sessions, total cost ${total:.2f}")
    open(path + ".summary.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("matrix")
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--regrade", action="store_true", help="regrade all sessions with the current rubrics")
    a = ap.parse_args()
    m = json.load(open(a.matrix))
    base = os.path.splitext(a.matrix)[0]
    if a.regrade:
        for c in m["cells"]:
            for k in range(1, m["repeats"] + 1):
                if os.path.exists(os.path.join(session_dir(c, k), "diagnosis.json")):
                    subprocess.run([sys.executable, "-m", "netsim.agent.grade", c["run"], f"{c['name']}-r{k}",
                                    "--rubric", rubric_file(c)], cwd=ROOT, capture_output=True)
        summarise(m, base)
        return
    if a.summary_only:
        summarise(m, base)
        return
    jobs = [(c, k) for k in range(1, m["repeats"] + 1) for c in m["cells"]]   # repeat-major: early coverage
    if a.dry_run:
        for c, k in jobs:
            print(c["name"], k, c["run"], c.get("profile"), c.get("playbook"))
        return
    budget = m.get("budget_usd", 50)
    with cf.ThreadPoolExecutor(a.parallel) as pool:
        futs = {}
        for c, k in jobs:
            spent = sum(cost_of(session_dir(cc, kk)) for cc in m["cells"] for kk in range(1, m["repeats"] + 1))
            if spent >= budget:
                print(f"budget reached (${spent:.2f}); stopping", flush=True)
                break
            futs[pool.submit(run_one, m, c, k)] = (c["name"], k)
            while len([f for f in futs if not f.done()]) >= a.parallel:
                cf.wait(futs, return_when=cf.FIRST_COMPLETED)
        for f in cf.as_completed(futs):
            name, k = futs[f]
            print(f"{name} r{k}: {f.result()}", flush=True)
    summarise(m, base)


if __name__ == "__main__":
    main()
