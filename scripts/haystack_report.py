#!/usr/bin/env python3
"""Search behaviour of agent sessions in a matrix: how fast the agent finds the
incident's devices, and whether decoys pull it away.

  scripts/haystack_report.py results/matrix2.json

Per session:
  first_hit     tool-call number of the first call naming an incident device
                (any device of the incident's sites, in the arguments)
  decoy_looks   calls whose arguments name a device that carried a decoy fault
  decoy_blamed  submitted causes on a decoy device
  chars         total characters of tool results the agent read
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from netsim.emu.background import protected_devices   # noqa: E402


def mentions(args, devs):
    txt = json.dumps(args)
    return any(f'"{d}"' in txt or f"{d}:" in txt for d in devs)


def main():
    m = json.load(open(sys.argv[1]))
    rows = []
    for cell in m["cells"]:
        gt = json.load(open(os.path.join(ROOT, cell["run"], "ground_truth.json")))
        topo = gt["topology"]
        base = gt["scenario"].get("variant_of") or gt["scenario"]["name"]
        rubric_sc = json.load(open(os.path.join(ROOT, "scenarios", f"{base}.json")))
        incident = protected_devices(rubric_sc, topo)
        decoys = {f["target"].split(":")[0] for f in gt["faults"] if f.get("decoy")}
        for k in range(1, m["repeats"] + 1):
            sdir = os.path.join(ROOT, cell["run"], "agent", f"{cell['name']}-r{k}")
            if not os.path.exists(os.path.join(sdir, "grade.json")):
                continue
            calls = [json.loads(l) for l in open(os.path.join(sdir, "calls.jsonl"))]
            grade = json.load(open(os.path.join(sdir, "grade.json")))
            first = next((c["seq"] for c in calls if mentions(c["args"], incident)), None)
            rows.append({"cell": cell["name"], "repeat": k, "score": grade["grade"]["score"],
                         "status": grade["submitted"]["status"], "calls": len(calls),
                         "first_hit": first,
                         "decoy_looks": sum(mentions(c["args"], decoys) for c in calls),
                         "decoy_blamed": sum(1 for d, _ in grade["submitted"]["causes"] if d in decoys),
                         "chars": sum(c["result_chars"] for c in calls)})
    by = collections.defaultdict(list)
    for r in rows:
        by[r["cell"]].append(r)
    print("| cell | n | score | full solves | calls | first call on incident | decoy look-ups | decoys blamed | result chars |")
    print("|---|---|---|---|---|---|---|---|---|")
    for cell in m["cells"]:
        rs = by.get(cell["name"])
        if not rs:
            continue
        avg = lambda k: sum(r[k] or 0 for r in rs) / len(rs)
        fh = [r["first_hit"] for r in rs]
        print(f"| {cell['name']} | {len(rs)} | {avg('score'):.2f} | {sum(r['score'] == 1 for r in rs)}/{len(rs)} | "
              f"{avg('calls'):.0f} | {', '.join(str(x) for x in fh)} | {avg('decoy_looks'):.1f} | "
              f"{sum(r['decoy_blamed'] for r in rs)} | {avg('chars') / 1000:.0f}k |")
    with open(os.path.splitext(sys.argv[1])[0] + ".haystack.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()
