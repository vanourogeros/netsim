"""Is the rubric true in the recording?

  python3 -m netsim.exp.verify runs/<id> [--incident N] [--scenario FILE]

A rubric says what a correct answer must state. Before any agent is graded against it,
each statement should hold in the recorded run. Rubrics therefore carry `checks`:
small predicates over the recording at the moment the ticket is picked up, each tied
to a fact, a pitfall's premise or the status. This module evaluates them.

Check kinds (all read the recording, never the agent's tools):
  oper          node, if, state                  interface state in the last counter sample
  metric        node, name, [labels], op, value, [agg: all|any]   last value of matching series
  route_via     node, prefix, if                 the selected route leaves by this interface
  iface_mtu     node, if, value                  running MTU in the device snapshot
  snapshot      node, command, regex, [present]  text in a captured command output
  drops         node, if, op, value              packets dropped on send since the fault began
  flows         src, op, value                   delivered share of what the host's transfers asked for
  probe_loss    src, dst, op, value              loss of small probes in the last 20 s
  topo          node, key, op, value             an attribute of the ground-truth topology
  fault_active / fault_reverted                  the incident's faults at the analysis time
Exit status 1 if a check fails or a fact has no check and no stated reason.
"""
import json
import operator
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OPS = {"==": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


class Recording:
    def __init__(self, run_dir, incident=None):
        self.dir = run_dir
        self.gt = json.load(open(f"{run_dir}/ground_truth.json"))
        self.t0 = self.gt["timestamps"]["traffic_start"]
        self.inc = self.gt["incidents"][incident] if incident is not None else None
        an = self.inc["analysis_at_s"] if self.inc else self.gt["analysis_at_s"]
        self.now = self.t0 + an
        self.faults = [self.gt["faults"][i] for i in self.inc["fault_indexes"]] if self.inc else \
            [f for f in self.gt["faults"] if not f.get("background")]
        self.since = min([f.get("t_applied") or self.now for f in self.faults] or [self.now])
        self.snapdir = f"{run_dir}/snapshots/" + (f"incident-{incident}" if incident is not None else "analysis")
        self._c = {}

    def stream(self, kind):
        if kind not in self._c:
            with open(f"{self.dir}/telemetry/{kind}.jsonl") as f:
                self._c[kind] = [r for r in map(json.loads, f) if r["ts"] <= self.now]
        return self._c[kind]

    def snap(self, node, command):
        s = json.load(open(f"{self.snapdir}/{node}.json"))
        return (s["commands"].get(command) or {}).get("stdout") or ""


def _cmp(c, got):
    return OPS[c["op"]](got, c["value"]), f"{got} {c['op']} {c['value']}"


def run_check(r, c):
    k = c["kind"]
    if k == "oper":
        rows = [x for x in r.stream("counters") if x["node"] == c["node"] and x["if"] == c["if"]]
        return (bool(rows) and rows[-1]["oper"] == c["state"]), f"{c['node']} {c['if']} is {rows[-1]['oper'] if rows else 'unseen'}"
    if k == "metric":
        last, seen = {}, 0
        for x in r.stream("metrics"):
            if x["node"] == c["node"] and x["name"] == c["name"] and all(x["labels"].get(a) == b for a, b in c.get("labels", {}).items()):
                seen += 1
                if x["ts"] >= r.now - 15:          # a series that stopped reporting says nothing about now
                    last[json.dumps(x["labels"], sort_keys=True)] = x["value"]
        if not last:
            return False, f"no {'fresh ' if seen else ''}{c['name']} series on {c['node']}" + (" (it stopped reporting)" if seen else "")
        oks = [OPS[c["op"]](v, c["value"]) for v in last.values()]
        return (any(oks) if c.get("agg") == "any" else all(oks)), f"{c['node']} {c['name']} = {sorted(last.values())}"
    if k == "route_via":
        text = r.snap(c["node"], "show ip route")
        block, on = [], False
        for line in text.splitlines():
            if re.match(r"^\S+\s+" + re.escape(c["prefix"]) + r"\b", line):
                on = True
            elif on and not line.startswith(" "):
                break
            if on:
                block.append(line)
        used = [m.group(1) for line in block if line.lstrip().startswith("*") or re.match(r"^\S+>\*", line)
                for m in [re.search(r", (\w+)[,\s]", line)] if m]
        return c["if"] in used, f"{c['node']} reaches {c['prefix']} via {used or 'no selected route'}"
    if k == "iface_mtu":
        m = re.search(rf"^Interface {re.escape(c['if'])} is .*?\bmtu (\d+)", r.snap(c["node"], "show interface"), re.S | re.M)
        return (bool(m) and int(m.group(1)) == c["value"]), f"{c['node']} {c['if']} running mtu {m.group(1) if m else 'unknown'}"
    if k == "snapshot":
        hit = bool(re.search(c["regex"], r.snap(c["node"], c["command"]), re.M))
        return hit == c.get("present", True), f"{c['node']} '{c['command']}' {'has' if hit else 'lacks'} /{c['regex']}/"
    if k == "drops":
        rows = [x for x in r.stream("counters") if x["node"] == c["node"] and x["if"] == c["if"] and x["ts"] >= r.since - 6]
        got = (rows[-1]["tx_dropped"] + rows[-1]["tx_discards"] - rows[0]["tx_dropped"] - rows[0]["tx_discards"]) if len(rows) > 1 else 0
        ok, d = _cmp(c, got)
        return ok, f"{c['node']} {c['if']} dropped on send since the fault: {d}"
    if k == "flows":
        plan = {x["flow_id"]: x for x in map(json.loads, open(f"{r.dir}/ground_truth/traffic.jsonl"))}
        want = got = n = 0
        for x in map(json.loads, open(f"{r.dir}/traffic_results.jsonl")):
            p = plan.get(x["flow_id"])
            if p and p["src"] == c["src"] and p["t_start"] >= r.since + 10 and p["t_start"] + p["duration_s"] <= r.now:
                want += p["rate_mbit"] * 1e6 / 8 * p["duration_s"]
                got += x.get("bytes_received") or 0
                n += 1
        if not n:
            return False, f"no transfers from {c['src']} between the fault and the ticket"
        ok, d = _cmp(c, round(got / want, 2))
        return ok, f"{n} transfers from {c['src']} delivered share {d}"
    if k == "probe_loss":
        rows = [x for x in r.stream("probes") if x["src"] == c["src"] and x["dst"] == c["dst"] and x["ts"] >= r.now - 20]
        if not rows:
            return False, f"no probes {c['src']} to {c['dst']}"
        ok, d = _cmp(c, round(sum(not x["ok"] for x in rows) / len(rows), 2))
        return ok, f"small probes {c['src']} to {c['dst']} loss {d}"
    if k == "topo":
        ok, d = _cmp(c, r.gt["topology"]["nodes"][c["node"]][c["key"]])
        return ok, f"{c['node']} {c['key']} {d}"
    if k in ("fault_active", "fault_reverted"):
        act = [bool(f.get("t_applied")) and f["t_applied"] <= r.now and not (f.get("t_reverted") and f["t_reverted"] <= r.now)
               for f in r.faults]
        ok = all(act) if k == "fault_active" else not any(act)
        return ok, f"{sum(act)} of {len(act)} faults in place at the analysis time"
    return False, f"unknown check kind {k}"


def rubric_for(run_dir, incident, scenario=None):
    """The rubric with its checks: from the given scenario file, else the run's own, else
    the scenario file the run was generated from (runs recorded before checks existed)."""
    gt = json.load(open(f"{run_dir}/ground_truth.json"))
    own = (gt["incidents"][incident] if incident is not None else gt["scenario"]).get("grading", {})
    if scenario is None and own.get("checks"):
        return own
    name = gt["scenario"]["name"]
    for path in ([scenario] if scenario else []) + [f"{ROOT}/scenarios/{name}.json", f"{ROOT}/scenarios/generated/{name[4:]}.json"]:
        if path and os.path.exists(path):
            sc = json.load(open(path))
            g = (sc["incidents"][incident] if incident is not None else sc).get("grading", {})
            if g.get("checks") or scenario:
                if g.get("facts") != own.get("facts"):
                    g = dict(g, note="the scenario file's rubric differs from the one recorded with this run")
                return g
    return own


def verify(run_dir, incident=None, scenario=None):
    """[(target, text, ok, detail)] for every check, plus facts left without one."""
    g = rubric_for(run_dir, incident, scenario)
    r = Recording(run_dir, incident)
    out, covered = [], set()
    if g.get("note"):
        out.append(("note", "", True, g["note"]))
    for c in g.get("checks", []):
        covered.add(c["for"])
        ok, detail = run_check(r, c)
        out.append((c["for"], c.get("says", ""), ok, detail))
    want = {"ongoing": "fault_active", "resolved": "fault_reverted"}.get(g.get("status"))
    if want and "status" not in covered:
        ok, detail = run_check(r, {"kind": want})
        out.append(("status", f"status is {g['status']}", ok, detail))
    for i, fact in enumerate(g.get("facts", []), 1):
        if f"fact:{i}" not in covered:
            why = (g.get("unchecked") or {}).get(str(i))
            out.append((f"fact:{i}", fact[:90], bool(why), f"not checked: {why}" if why else "NO CHECK for this fact"))
    return out


def main(argv):
    run_dir = argv[0].rstrip("/")
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    gt = json.load(open(f"{run_dir}/ground_truth.json"))
    incs = [int(opt("--incident"))] if opt("--incident") is not None else \
        (list(range(len(gt["incidents"]))) if gt.get("incidents") else [None])
    bad = 0
    for i in incs:
        res = verify(run_dir, i, opt("--scenario"))
        print(f"{os.path.basename(run_dir)} incident {i if i is not None else '-'}"
              + (f" ({gt['incidents'][i]['name']})" if i is not None else "") + f": {sum(ok for *_, ok, _ in res)} of {len(res)} hold")
        for target, says, ok, detail in sorted(res, key=lambda x: x[0]):
            print(f"  {'ok  ' if ok else 'FAIL'} {target:<10} {detail}" + (f"   [{says}]" if says and not ok else ""))
            bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
