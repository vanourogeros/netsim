"""Results ledger: every judged session in one standard record, and the history per dimension.

  python3 -m netsim.exp.ledger collect      # rebuild results/ledger.jsonl from all experiments
  python3 -m netsim.exp.ledger history      # per dimension: what was varied, where, and what came out
  python3 -m netsim.exp.ledger pitfalls     # per task: how often each pitfall was committed, and each fact missed
  python3 -m netsim.exp.ledger failures     # failure modes read from the notes: how common, on which tasks; uncoded sessions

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


def _file_fp(rel):
    """Fingerprint of a specification file as it is now, so a later edit shows up as a different value."""
    path = os.path.join(ROOT, rel) if rel else None
    return _fp(open(path).read()) if path and os.path.exists(path) else None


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
                    "network_spec": _file_fp(plan.get("network")),
                    "incident_spec": _file_fp(intake.get(c["family"]) if isinstance(intake, dict) else intake),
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
                    # how it went wrong, in free text: the judge's note on any answer that was not fully right
                    "failure_note": v.get("comment") if j["score"] < 1 else None,
                    "unrelated_blamed": j.get("unrelated_blamed") or [],
                    "tool_calls": len(calls), "cost_usd": float(m.group(1)) if m else None})
    fm_path = f"{ROOT}/results/failure_modes.json"      # failure modes coded from the notes, where someone has read them
    coded = json.load(open(fm_path))["sessions"] if os.path.exists(fm_path) else {}
    for r in rows:
        r["failure_modes"] = coded.get(f"{r['recording']}/{r['session']}", [] if r["fully_right"] else None)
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


def failures():
    """Failure modes as they were observed, not as they were anticipated. Each session that was not
    fully right has a free-text note; results/failure_modes.json holds the modes someone read out of
    those notes and which sessions show which. New sessions appear here as uncoded until read."""
    rows = [json.loads(l) for l in open(LEDGER)]
    fm = json.load(open(f"{ROOT}/results/failure_modes.json"))
    bad = [r for r in rows if not r["fully_right"]]
    print(f"{len(rows)} sessions, {len(bad)} not fully right, {sum(r['failure_modes'] is None for r in bad)} not yet coded")
    tasks = sorted({r["task"] for r in rows})
    print(f"{'mode':<28}{'all':>5}  " + "  ".join(f"{t:>12}" for t in tasks))
    for mode in fm["modes"]:
        hit = [r for r in bad if mode in (r["failure_modes"] or [])]
        print(f"{mode:<28}{len(hit):>5}  " + "  ".join(f"{sum(r['task'] == t for r in hit):>12}" for t in tasks))
    print(f"{'(sessions per task)':<28}{len(rows):>5}  " + "  ".join(f"{sum(r['task'] == t for r in rows):>12}" for t in tasks))
    for r in bad:
        if r["failure_modes"] is None:
            print(f"  uncoded: {r['recording']}/{r['session']}: {(r['failure_note'] or '')[:160]}")


if __name__ == "__main__":
    {"collect": collect, "history": history, "pitfalls": pitfalls, "failures": failures}[sys.argv[1]]()
