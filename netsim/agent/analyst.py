"""An analyst reads one agent session and says how the investigation went, in its own words.

  python3 -m netsim.agent.analyst runs/<id> <session> [<session> ...] [--model sonnet]
  python3 -m netsim.agent.analyst --synthesise runs/<id>/agent/*/analysis.json ...

The judge marks an answer against criteria written in advance. The analyst does what a person
reviewing the session would do: it reads the whole trace (the agent's notes, every tool call and
a shortened result) next to the ground truth, and reports what evidence the agent looked at, what
decisive evidence it never touched or misread, the step where it committed to its conclusion, and
the failure modes it sees, without a fixed list to choose from. `--synthesise` gives a second
reader all analyses and asks for the recurring modes across them.

Output: runs/<id>/agent/<session>/analysis.json; the synthesis is printed and can be redirected.
The analyst is a model reading a model: treat its report as a first reading to be spot-checked.
"""
import json
import os
import subprocess
import sys

PROMPT = """You are reviewing how a troubleshooting agent investigated a network ticket. You are given the
ground truth (which the agent never saw), the grading criteria, the judge's verdict, and the full
trace of the session: the agent's own notes between tool calls, each tool call with its arguments,
and a shortened copy of each result.

Ground truth (hidden from the agent):
{truth}

Grading criteria:
{rubric}

Judge's verdict: score {score}; {comment}

Ticket given to the agent:
{ticket}

Session trace ({n} steps):
{trace}

Final answer:
{answer}

Report as a careful reviewer would, in plain words, from the trace only. Do not choose from a
fixed list of failure types; describe what you see. Reply with JSON of this shape:
{{"outcome": "one sentence: what the agent concluded and whether that was right",
  "evidence_examined": ["what it actually looked at that bore on the true cause, with the step number"],
  "evidence_missed": ["decisive evidence that was available through its tools and that it never queried, or queried and misread; say which"],
  "evidence_unavailable": ["decisive evidence that no tool could have shown it"],
  "turning_point": {{"step": <number or null>, "what": "the moment it committed to its conclusion or turned away from the true cause, and why, as far as the trace shows"}},
  "failure_modes": [{{"mode": "a short phrase naming the way it went wrong", "explanation": "one or two sentences tied to steps in the trace"}}],
  "what_would_have_helped": "one sentence: the smallest change to the agent's approach, its tools or its instructions that would likely have led to the right answer"}}
If the answer was fully right, failure_modes is an empty list."""


def trace(sdir, limit=70000, per_result=500):
    """The session as numbered steps: agent notes, tool calls with arguments, results cut short."""
    steps, results = [], {}
    for line in open(f"{sdir}/transcript.jsonl"):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        msg = o.get("message") or {}
        for c in msg.get("content") or []:
            if not isinstance(c, dict):
                continue
            if o.get("type") == "assistant" and c.get("type") in ("text", "thinking"):
                t = (c.get("text") or c.get("thinking") or "").strip()
                if t:
                    steps.append(("note", t[:900]))
            elif o.get("type") == "assistant" and c.get("type") == "tool_use":
                steps.append(("call", c["id"], c["name"].replace("mcp__netops__", ""), json.dumps(c.get("input"))[:400]))
            elif o.get("type") == "user" and c.get("type") == "tool_result":
                body = c.get("content")
                if isinstance(body, list):
                    body = " ".join(x.get("text", "") for x in body if isinstance(x, dict))
                results[c.get("tool_use_id")] = " ".join(str(body).split())
    out, k = [], 0
    for s in steps:
        k += 1
        if s[0] == "note":
            out.append(f"[{k}] agent: {s[1]}")
        else:
            r = results.get(s[1], "")
            out.append(f"[{k}] call {s[2]} {s[3]}\n     -> {r[:per_result]}" + (f" ... ({len(r)} chars)" if len(r) > per_result else ""))
    text = "\n".join(out)
    if len(text) > limit:                      # keep the start and the end, where the turn usually is
        text = text[:limit * 2 // 3] + "\n[... middle of the trace left out ...]\n" + text[-limit // 3:]
    return text, k


def analyse(run_dir, session, model="sonnet"):
    sdir = f"{run_dir}/agent/{session}"
    gt = json.load(open(f"{run_dir}/ground_truth.json"))
    diag = json.load(open(f"{sdir}/diagnosis.json"))
    j = json.load(open(f"{sdir}/judge.json"))
    inc = diag.get("incident")
    src = gt["incidents"][inc] if inc is not None else gt["scenario"]
    faults = [gt["faults"][i] for i in src.get("fault_indexes", [])] if inc is not None else [f for f in gt["faults"] if not f.get("background")]
    truth = "\n".join(f"- {f['type']} on {f['target']}" + (f" {json.dumps(f.get('params'))}" if f.get("params") else "") for f in faults) or \
        "- nothing is broken; the facts in the grading criteria are what is true"
    hidden = [k for k, n in gt["topology"].get("nodes", {}).items() if n.get("role") in ("switch", "isp")]
    if hidden:
        truth += f"\n- equipment that exists but is in none of the agent's tools: {', '.join(hidden)}" \
                 + "".join(f" ({k}: port MTU {gt['topology']['nodes'][k]['port_mtu']})" for k in hidden if gt["topology"]["nodes"][k].get("port_mtu"))
    g = src["grading"]
    rubric = "Facts a right answer states:\n" + "\n".join(f"  {i}. {f}" for i, f in enumerate(g.get("facts", []), 1)) \
        + "\nPitfalls:\n" + "\n".join(f"  {i}. {f}" for i, f in enumerate(g.get("pitfalls", []), 1))
    ticket = src["ticket"]["text"]
    for line in open(f"{sdir}/calls.jsonl"):
        pass
    tr, n = trace(sdir)
    answer = open(f"{sdir}/final_answer.md").read()[:6000] if os.path.exists(f"{sdir}/final_answer.md") else ""
    prompt = PROMPT.format(truth=truth, rubric=rubric, score=j["score"], comment=j["verdict"].get("comment", ""), ticket=ticket,
                           trace=tr, n=n, answer=answer)
    p = subprocess.run(["claude", "-p", prompt, "--model", model, "--tools", "", "--strict-mcp-config", "--output-format", "json",
                        "--no-session-persistence"], capture_output=True, text=True, cwd="/tmp")
    out = json.loads(p.stdout)
    txt = out.get("result", "")
    a = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    a.update(session=session, score=j["score"], steps=n, analyst_model=model, analyst_cost_usd=out.get("total_cost_usd"))
    json.dump(a, open(f"{sdir}/analysis.json", "w"), indent=1)
    return a


SYNTH = """Below are reviewers' reports on {n} sessions in which a troubleshooting agent investigated network tickets.
Each report lists the failure modes one reviewer saw, in free words. Group them into the recurring modes
across sessions. Do not start from a fixed list. Reply with JSON:
{{"modes": [{{"name": "short name", "definition": "one sentence", "sessions": ["session ids that show it"],
             "typical_turning_point": "one sentence", "what_would_help": "one sentence"}}],
  "one_off": ["modes seen once, in a phrase each"],
  "note": "anything a reader should know about the reliability of this grouping"}}

Reports:
{reports}"""


def synthesise(paths, model="sonnet"):
    reps = []
    for p in paths:
        a = json.load(open(p))
        reps.append(json.dumps({k: a.get(k) for k in ("session", "score", "outcome", "turning_point", "failure_modes", "what_would_have_helped")}))
    p = subprocess.run(["claude", "-p", SYNTH.format(n=len(reps), reports="\n".join(reps)), "--model", model, "--tools", "",
                        "--strict-mcp-config", "--output-format", "json", "--no-session-persistence"], capture_output=True, text=True, cwd="/tmp")
    out = json.loads(p.stdout)
    txt = out.get("result", "")
    s = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    s["synthesis_cost_usd"] = out.get("total_cost_usd")
    return s


if __name__ == "__main__":
    argv = sys.argv[1:]
    model = argv[argv.index("--model") + 1] if "--model" in argv else "sonnet"
    if "--model" in argv:
        i = argv.index("--model")
        del argv[i:i + 2]
    if argv[0] == "--synthesise":
        print(json.dumps(synthesise(argv[1:], model), indent=1))
    else:
        for s in argv[1:]:
            a = analyse(argv[0].rstrip("/"), s, model)
            print(f"{s}: {len(a['failure_modes'])} failure modes, turning point at step {a['turning_point'].get('step')}, ${a.get('analyst_cost_usd') or 0:.2f}")
