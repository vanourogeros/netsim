"""Grade a submitted diagnosis against the scenario's rubric.

  python3 -m netsim.agent.grade RUN_DIR [SESSION ...] [--rubric scenarios/X.json]

All sessions if none given. The rubric comes from the run's ground truth, or from
a scenario file with --rubric (when the rubric was corrected after the run).

Rubric (scenario "grading"):
  status:  expected status at analysis time ("ongoing" | "resolved" | "no_fault")
  causes:  [{device, categories: {category: credit}}]  each expected cause is
           matched by the best submitted cause on the same device
  acceptable: [{device, categories: [...]}]  true but secondary causes: naming them
           is not penalised (precision) and not required (recall)
  pitfalls: free-text statements a good answer must not make (for a judge; listed, not scored)

Scores (0..1): status, cause_recall (mean best credit per expected cause),
localisation (share of expected devices named in any cause), precision
(share of submitted causes that match an expected cause), and the mean of
status, cause_recall and precision as "score". Also reports effort from calls.jsonl.
"""
import json
import os
import sys


def grade(rubric, diag):
    exp = rubric.get("causes", [])
    sub = diag.get("causes", [])
    status = float(diag.get("status") == rubric.get("status"))
    best, used = [], set()
    for e in exp:     # each submitted cause can satisfy one expected cause
        cands = [(e["categories"].get(c["category"], 0.0), j) for j, c in enumerate(sub)
                 if c.get("device") == e["device"] and j not in used]
        b = max(cands, default=(0.0, None))
        best.append(b[0])
        if b[0] > 0:
            used.add(b[1])
    recall = sum(best) / len(exp) if exp else float(not sub)
    devices = {e["device"] for e in exp}
    named = {c.get("device") for c in sub}
    loc = len(devices & named) / len(devices) if devices else 1.0
    ok_extra = {(a["device"], c) for a in rubric.get("acceptable", []) for c in a["categories"]}
    fine = used | {j for j, c in enumerate(sub) if (c.get("device"), c.get("category")) in ok_extra}
    prec = len(fine) / len(sub) if sub else float(not exp)
    return {"status": status, "cause_recall": round(recall, 3), "localisation": round(loc, 3),
            "precision": round(prec, 3), "score": round((status + recall + prec) / 3, 3),
            "per_cause": [{"device": e["device"], "credit": c} for e, c in zip(exp, best)]}


def effort(calls_path):
    calls = [json.loads(l) for l in open(calls_path)] if os.path.exists(calls_path) else []
    tools = {}
    for c in calls:
        tools[c["tool"]] = tools.get(c["tool"], 0) + 1
    return {"tool_calls": len(calls), "errors": sum(1 for c in calls if c["error"]),
            "truncated_results": sum(1 for c in calls if c.get("truncated")),
            "result_chars": sum(c["result_chars"] for c in calls), "by_tool": tools}


def main():
    argv = sys.argv[1:]
    rubric_file = None
    if "--rubric" in argv:
        i = argv.index("--rubric")
        rubric_file = argv[i + 1]
        del argv[i:i + 2]
    run_dir = argv[0]
    gt = json.load(open(f"{run_dir}/ground_truth.json"))
    rubric = (json.load(open(rubric_file)) if rubric_file else gt["scenario"]).get("grading")
    if not rubric:
        sys.exit("scenario has no grading rubric")
    base = f"{run_dir}/agent"
    sessions = argv[1:] or (sorted(os.listdir(base)) if os.path.isdir(base) else [])
    for s in sessions:
        p = f"{base}/{s}/diagnosis.json"
        if not os.path.exists(p):
            print(f"{s}: no diagnosis submitted")
            continue
        diag = json.load(open(p))
        res = {"session": s, "grade": grade(rubric, diag), "effort": effort(f"{base}/{s}/calls.jsonl"),
               "submitted": {"status": diag.get("status"),
                             "causes": [(c.get("device"), c.get("category")) for c in diag.get("causes", [])]},
               "pitfalls_to_check": rubric.get("pitfalls", []), "rubric_from": rubric_file or "ground_truth"}
        with open(f"{base}/{s}/grade.json", "w") as f:
            json.dump(res, f, indent=1)
        print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
