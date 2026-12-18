"""Results ledger: every judged session in one standard record, and the history per dimension.

  python3 -m netsim.exp.ledger collect      # rebuild results/ledger.jsonl from all experiments
  python3 -m netsim.exp.ledger history      # per dimension: what was varied, where, and what came out
  python3 -m netsim.exp.ledger pitfalls     # per task: how often each pitfall was committed, and each fact missed

One row per judged session. A row says what was tested (network description, incident intake,
task, the level of every varied factor and the dimension it belongs to), with what (agent model,
tool profile, prompt and rubric fingerprints, judge), on which recording, and what came out
(score, fully right, the two process measures, tool calls, cost, when). Rows are derived from
the experiment plans and session directories, so the ledger can always be rebuilt; fingerprints
make it visible when a prompt or rubric changed between two results that look comparable.
"""
import glob
import hashlib
import json
import os
import re
import sys
import time

from .report import load, wilson

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = f"{ROOT}/results/ledger.jsonl"
RUBRICS = {}


def _fp(text):
    return hashlib.blake2b(text.encode(), digest_size=4).hexdigest()


def _prompt_fp():
    m = re.search(r'SYSTEM="(.*?)"\n', open(f"{ROOT}/scripts/run_agent.sh").read(), re.S)
    return _fp(m.group(1)) if m else None


def plans_measures(plan):
    return dict({"cause": "named the cause", "record": "trusted the record"}, **plan.get("measures", {}))


def collect():
    rows = []
    prompt = _prompt_fp()
    for path in sorted(glob.glob(f"{ROOT}/experiments/*.plan.json")):
        plan = json.load(open(path))
        sess = json.load(open(path.replace(".plan.json", ".sessions.json")))["cells"]
        for c in plan["cells"]:
            for d in sess.get(c["cell"], []):
                if not os.path.exists(d + "/judge.json"):
                    continue
                j = json.load(open(d + "/judge.json"))
                v = j["verdict"]
                diag = json.load(open(d + "/diagnosis.json"))
                run_dir = os.path.dirname(os.path.dirname(d))
                gt = json.load(open(run_dir + "/ground_truth.json"))
                inc = diag.get("incident")
                rubric = (gt["incidents"][inc] if inc is not None else gt["scenario"])["grading"]
                head = open(d + "/final_answer.md").read() if os.path.exists(d + "/final_answer.md") else ""
                m = re.search(r"cost_usd=([\d.]+)", head)
                calls = [json.loads(l) for l in open(d + "/calls.jsonl")]
                intake = plan.get("incident_intake") or {}
                rfp = _fp(json.dumps({k: rubric.get(k) for k in ("status", "facts", "pitfalls")}, sort_keys=True))
                RUBRICS[rfp] = {"task": c["family"], "facts": rubric.get("facts", []), "pitfalls": rubric.get("pitfalls", [])}
                rows.append({
                    "experiment": plan["name"], "network": plan.get("network"),
                    "incident_intake": intake.get(c["family"]) if isinstance(intake, dict) else intake,
                    "task": c["family"], "cell": c["cell"],
                    "factors": c["levels"],
                    "dimensions": [{"dimension": plan["factors"][f].get("dimension", f), "factor": f, "level": lv}
                                   for f, lv in c["levels"].items()],
                    "agent": {"model": plan.get("model", "sonnet"), "tool_profile": ",".join(diag.get("profile", [])) or None,
                              "prompt": prompt},
                    "recording": os.path.relpath(run_dir, ROOT), "session": os.path.basename(d),
                    "rubric": _fp(json.dumps({k: rubric.get(k) for k in ("status", "facts", "pitfalls")}, sort_keys=True)),
                    "judge": j.get("model", "sonnet"),
                    "at": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(calls[0]["ts"])) if calls else None,
                    "score": j["score"], "fully_right": j["score"] == 1,
                    # every rubric item as the judge marked it, so nothing rests on two summary flags
                    "facts_stated": [bool(f["stated"]) for f in sorted(v["facts"], key=lambda x: x["fact"])],
                    "pitfalls_committed": [bool(p["committed"]) for p in sorted(v["pitfalls"], key=lambda x: x["pitfall"])],
                    # two rubric items each task designates: the fact that is "the cause" and the pitfall that is
                    # "relied on a misleading record"; what they say differs per task (measures gives the wording)
                    "measures": plans_measures(plan), "key_fact": c["key_fact"], "key_pitfall": c["record_pitfall"],
                    "named_cause": bool(next((f["stated"] for f in v["facts"] if f["fact"] == c["key_fact"]), False)),
                    "record_pitfall": bool(next((p["committed"] for p in v["pitfalls"] if p["pitfall"] == c["record_pitfall"]), False)),
                    "tool_calls": len(calls), "cost_usd": float(m.group(1)) if m else None})
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(f"{ROOT}/results/rubrics.json", "w") as f:     # the wording behind each rubric fingerprint
        json.dump(RUBRICS, f, indent=1)
    with open(LEDGER, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"results/ledger.jsonl: {len(rows)} sessions from {len({r['experiment'] for r in rows})} experiments, "
          f"{len({r['recording'] for r in rows})} recordings, rubric versions {len({(r['task'], r['rubric']) for r in rows})}")


def history():
    rows = [json.loads(l) for l in open(LEDGER)]
    plans = {os.path.basename(p)[:-10]: json.load(open(p)) for p in glob.glob(f"{ROOT}/experiments/*.plan.json")}
    by = {}
    for r in rows:
        for f, lv in r["factors"].items():
            dim = plans[r["experiment"]]["factors"][f].get("dimension", f)
            by.setdefault(dim, {}).setdefault((r["experiment"], r["task"], f), {}).setdefault(str(lv), []).append(r)
    for dim in sorted(by):
        print(dim)
        for (exp, task, f), levels in sorted(by[dim].items()):
            parts = []
            for lv, rs in levels.items():
                k, n = sum(x["fully_right"] for x in rs), len(rs)
                lo, hi = wilson(k, n)
                parts.append(f"{lv}: {k} of {n} ({lo:.0%}-{hi:.0%})")
            if len(levels) > 1:
                print(f"  {exp}/{task}, factor {f}:  " + "   ".join(parts))


def pitfalls():
    """What agents got wrong, in the rubric's own words: the data worth keeping from every experiment."""
    rows = [json.loads(l) for l in open(LEDGER)]
    rub = json.load(open(f"{ROOT}/results/rubrics.json"))
    by = {}
    for r in rows:
        by.setdefault((r["experiment"], r["task"], r["rubric"]), []).append(r)
    for (exp, task, fp), rs in sorted(by.items()):
        n = len(rs)
        print(f"{exp}/{task} ({n} sessions, rubric {fp})")
        for i, text in enumerate(rub[fp]["pitfalls"]):
            k = sum(x["pitfalls_committed"][i] for x in rs if i < len(x["pitfalls_committed"]))
            print(f"  pitfall committed {k:>2} of {n}: {text[:110]}")
        for i, text in enumerate(rub[fp]["facts"]):
            k = sum(not x["facts_stated"][i] for x in rs if i < len(x["facts_stated"]))
            if k:
                print(f"  fact missed       {k:>2} of {n}: {text[:110]}")


if __name__ == "__main__":
    {"collect": collect, "history": history, "pitfalls": pitfalls}[sys.argv[1]]()
