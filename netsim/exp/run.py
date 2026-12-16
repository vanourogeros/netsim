"""Experiment runner: every cell of a plan, on one recorded run.

  python3 -m netsim.exp.run experiments/<name>.plan.json runs/<id> [--only REGEX] [--n K] [--parallel P] [--dry]

Input   the plan, a recorded run of the plan's scenario, NetBox loaded for that run
Does    for each inventory state the plan needs: set NetBox to it, then run the missing
        sessions of all cells with that state in parallel (agent, then judge). Sessions
        that already have a judgement are kept, so a stopped run resumes. NetBox is put
        back to its default state at the end, also on failure.
Output  runs/<id>/agent/<name>-<cell>-rK/ per session; experiments/<name>.sessions.json
        (cell -> session directories, including adopted earlier sessions)
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main(argv):
    plan_path, run_dir = argv[0], argv[1].rstrip("/")
    opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    plan = json.load(open(plan_path))
    n, par, only = int(opt("--n", plan["sessions_per_cell"])), int(opt("--parallel", 8)), re.compile(opt("--only", "."))
    jobs, sessions = {}, {}
    for c in plan["cells"]:
        dirs = [os.path.join(ROOT, a.replace(":", "/agent/")) for a in c["adopt"]]
        have = len(dirs)
        for k in range(1, n + 1):
            if have >= n:
                break
            name = f"{plan['name']}-{c['cell']}-r{k}"
            d = f"{run_dir}/agent/{name}"
            dirs.append(d)
            have += 1
            if only.search(c["cell"]) and not os.path.exists(d + "/judge.json"):
                jobs.setdefault(json.dumps(c["inventory"], sort_keys=True), []).append((c, name))
        sessions[c["cell"]] = dirs
    todo = sum(len(v) for v in jobs.values())
    print(f"{len(plan['cells'])} cells, {todo} sessions to run, in {len(jobs)} inventory state(s)")
    with open(plan_path.replace(".plan.json", ".sessions.json"), "w") as f:
        json.dump({"run": run_dir, "cells": sessions}, f, indent=1)
    if "--dry" in argv or not todo:
        return

    def one(job):
        c, name = job
        env = dict(os.environ, PROFILE=c["profile"], INCIDENT=str(c["incident"]), TICKET=c["ticket"])
        with open(f"{run_dir}/.{name}.log", "w") as log:
            return name, subprocess.run([f"{ROOT}/scripts/run_agent.sh", run_dir, plan["model"], name], env=env,
                                        stdout=log, stderr=subprocess.STDOUT, cwd=ROOT).returncode
    reveal = lambda mode: subprocess.run([sys.executable, "-m", "netsim.netbox.reveal", run_dir, mode], cwd=ROOT, check=True)
    try:
        for state, group in sorted(jobs.items()):
            reveal("on" if json.loads(state).get("path_on_record") else "off")
            with concurrent.futures.ThreadPoolExecutor(par) as ex:
                for name, rc in ex.map(one, group):
                    print(f"  {name}: {'ok' if rc == 0 else 'FAILED rc=' + str(rc)}", flush=True)
    finally:
        reveal("off")


if __name__ == "__main__":
    main(sys.argv[1:])
