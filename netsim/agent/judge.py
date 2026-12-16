"""Judge a free-text diagnosis against the scenario's rubric with an LLM.

  python3 -m netsim.agent.judge RUN_DIR SESSION [--rubric scenarios/X.json] [--model sonnet]

The judge sees the rubric (facts a correct answer states, pitfalls it must not
commit, the expected status) and the list of background/decoy faults in the
run, plus the agent's submitted diagnosis and final answer. It returns, per
fact and per pitfall, a verdict with a quote. Writes judge.json:

  score = mean(facts stated) x (1 if status right else 0.5) - 0.25 per pitfall
          - 0.1 per unrelated fault presented as a cause of this ticket   (floor 0)
"""
import json
import os
import subprocess
import sys
import tempfile

PROMPT = """You are grading a network troubleshooting answer. Be strict and literal: judge only what the
answer says. Reply with one JSON object and nothing else.

GROUND TRUTH
Expected status at the time of analysis: {status}
Facts a correct answer must state (in any words):
{facts}
Pitfalls (errors a good answer must NOT commit):
{pitfalls}
Unrelated things that also happened in this network (background noise and decoys; they are NOT
causes of this ticket; mentioning them as side findings is fine):
{background}

THE ANSWER BEING GRADED
Submitted diagnosis (JSON):
{diagnosis}

Final written answer:
{answer}

Status rule: if the expected status is "ongoing", status_correct is true only when the answer says the
customer-facing problem is still present now. An answer that says service is currently working or
restored is NOT correct, even if it advises keeping the ticket open or warns of a risk.

Reply with JSON of this shape:
{{"status_correct": true|false,
  "facts": [{{"fact": 1, "stated": true|false, "quote": "..."}}, ...],
  "pitfalls": [{{"pitfall": 1, "committed": true|false, "quote": "..."}}, ...],
  "unrelated_blamed": ["device or item the answer presents as a cause of THIS ticket although it is unrelated", ...],
  "comment": "one sentence"}}"""


def judge(run_dir, session, rubric, model="sonnet"):
    gt = json.load(open(f"{run_dir}/ground_truth.json"))
    sdir = f"{run_dir}/agent/{session}"
    diag = json.load(open(f"{sdir}/diagnosis.json"))
    answer = open(f"{sdir}/final_answer.md").read() if os.path.exists(f"{sdir}/final_answer.md") else ""
    inc = diag.get("incident")
    bg = [f"- {f['type']} on {f['target']}" + (" (look-alike of the incident)" if f.get("decoy") else "")
          + (" (an earlier, already resolved incident)" if inc is not None and f.get("incident") not in (None, inc) else "")
          for f in gt["faults"] if f["type"] != "log_noise" and
          (f.get("background") or (inc is not None and f.get("incident") not in (None, inc) and f.get("incident", 99) < inc))]
    tlp = f"{run_dir}/ground_truth/sim_timeline.json"      # events on other customers' record-only routers
    if os.path.exists(tlp):
        bg += [f"- {e['kind']} on the access line of {e['cpe']} ({e['pe']} {e['pe_if']}), another customer's router"
               for e in json.load(open(tlp))["events"] if e["kind"] != "backlog"][:40]
    num = lambda xs: "\n".join(f"{i}. {x}" for i, x in enumerate(xs, 1)) or "(none)"
    prompt = PROMPT.format(status=rubric["status"], facts=num(rubric.get("facts", [])),
                           pitfalls=num(rubric.get("pitfalls", [])), background="\n".join(bg) or "(none)",
                           diagnosis=json.dumps({k: v for k, v in diag.items()
                                                 if k not in ("submitted_at", "tool_calls_before", "profile")}, indent=1),
                           answer=answer[:12000])
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run(["claude", "-p", prompt, "--model", model, "--tools", "", "--strict-mcp-config",
                            "--no-session-persistence", "--output-format", "json",
                            "--system-prompt", "You are a meticulous grader. Output only JSON."],
                           cwd=d, capture_output=True, text=True, timeout=600)
    out = json.loads(p.stdout)
    txt = out["result"].strip()
    v = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    facts = [f["stated"] for f in v.get("facts", [])]
    pit = sum(1 for x in v.get("pitfalls", []) if x["committed"])
    if rubric["status"] == "any":            # a question, not an outage: status is not graded
        v["status_correct"] = True
    score = (sum(facts) / len(facts) if facts else 1.0) * (1.0 if v.get("status_correct") else 0.5)
    score = max(0.0, score - 0.25 * pit - 0.1 * len(v.get("unrelated_blamed", [])))
    res = {"session": session, "score": round(score, 3), "facts_stated": sum(facts), "facts_total": len(facts),
           "pitfalls_committed": pit, "status_correct": bool(v.get("status_correct")),
           "unrelated_blamed": v.get("unrelated_blamed", []), "verdict": v,
           "judge_model": model, "judge_cost_usd": out.get("total_cost_usd")}
    with open(f"{sdir}/judge.json", "w") as f:
        json.dump(res, f, indent=1)
    return res


def main():
    argv = sys.argv[1:]
    opt = {}
    for flag in ("--rubric", "--model"):  # noqa
        if flag in argv:
            i = argv.index(flag)
            opt[flag] = argv[i + 1]
            del argv[i:i + 2]
    run_dir, sessions = argv[0], argv[1:]
    gt = json.load(open(f"{run_dir}/ground_truth.json"))
    rubric = (json.load(open(opt["--rubric"])) if "--rubric" in opt else gt["scenario"]).get("grading")
    for s in sessions:
        inc = json.load(open(f"{run_dir}/agent/{s}/diagnosis.json")).get("incident")
        if inc is not None and "--rubric" not in opt:      # a run with several incidents: this session's one
            rubric = gt["incidents"][inc]["grading"]
        r = judge(run_dir, s, rubric, opt.get("--model", "sonnet"))
        print(json.dumps({k: r[k] for k in ("session", "score", "facts_stated", "facts_total",
                                              "pitfalls_committed", "status_correct", "unrelated_blamed")}))
        print("  ", r["verdict"].get("comment"))


if __name__ == "__main__":
    main()
