"""Experiment generator: a spec in, a scenario and a plan out.

  python3 -m netsim.exp.plan experiments/<name>.json

Input   experiments/<name>.json
          base       scenario file giving the network
          families   fault families to include (netsim/exp/families.py)
          factors    factor name -> levels to cross (netsim/exp/factors.py)
          sessions_per_cell, agent {model, profile}, hypothesis
          adopt      optional: cell id -> ["runs/<id>:<session>", ...] sessions run before this system existed
Output  scenarios/generated/<name>.json   one incident per family, ready for ./lab up
        experiments/<name>.plan.json      every cell: incident, factor levels, how to run it
"""
import itertools
import json
import os
import sys

from ..emu import topo as T
from .factors import FACTORS, cell_id
from .families import FAMILIES, detour_sites

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def build(spec):
    sc = json.load(open(os.path.join(ROOT, spec["base"])))
    sc.update(spec.get("scenario_overrides", {}))
    sc["name"] = f"exp-{spec['name']}"
    sc["faults"] = []
    for k in ("ticket", "ticket_variants", "grading", "replicates"):
        sc.pop(k, None)
    sites = detour_sites(T.build(sc))
    if not sites:
        raise SystemExit("the base network has no site with two routers joined through customer switches")
    sc["incidents"] = [FAMILIES[f](dict(sites[0])) for f in spec["families"]]
    names = list(spec["factors"])
    from .dimensions import dimension_of
    unregistered = [n for n in names if not dimension_of(n)]
    if unregistered:                  # nothing is varied that was not written down first
        raise SystemExit(f"factors {unregistered} belong to no registered dimension; add them to netsim/exp/dimensions.py first")
    for n in names:
        bad = [v for v in spec["factors"][n] if v not in FACTORS[n]["levels"]]
        if bad:
            raise SystemExit(f"factor {n}: unknown levels {bad}")
    cells = []
    for idx, inc in enumerate(sc["incidents"]):
        for combo in itertools.product(*(spec["factors"][n] for n in names)):
            lv = dict(zip(names, combo))
            profile = spec["agent"]["profile"].split(",") + [FACTORS[n]["flag"] for n in names
                                                             if FACTORS[n]["kind"] == "profile" and lv[n]]
            cid = cell_id(inc["family"], lv)
            if spec.get("include") and not any(__import__("re").search(rx, cid) for rx in spec["include"]):
                continue                           # the experiment asks for a subset of the full cross
            cells.append({"cell": cid, "family": inc["family"], "incident": idx, "levels": lv,
                          "profile": ",".join(profile),
                          "ticket": "" if lv.get("ticket", "plain") == "plain" else lv["ticket"],
                          "inventory": {n: lv[n] for n in names if FACTORS[n]["kind"] == "inventory"},
                          "playbook": next((FACTORS[n]["files"][lv[n]] for n in names
                                            if FACTORS[n]["kind"] == "playbook" and lv[n] in FACTORS[n].get("files", {})), ""),
                          "key_fact": inc["key_fact"], "record_pitfall": inc["record_pitfall"],
                          "adopt": spec.get("adopt", {}).get(cid, [])})
    plan = {"name": spec["name"], "hypothesis": spec.get("hypothesis", ""), "scenario": f"scenarios/generated/{spec['name']}.json",
            "network": spec.get("network"), "incident_intake": spec.get("incident_intake"),
            "factors": {n: {"levels": spec["factors"][n], "meaning": FACTORS[n]["meaning"],
                            "dimension": FACTORS[n]["dimension"]} for n in names},
            "sessions_per_cell": spec["sessions_per_cell"], "model": spec["agent"]["model"], "cells": cells}
    return sc, plan


def main(path):
    spec = json.load(open(path))
    sc, plan = build(spec)
    os.makedirs(os.path.join(ROOT, "scenarios", "generated"), exist_ok=True)
    with open(os.path.join(ROOT, plan["scenario"]), "w") as f:
        json.dump(sc, f, indent=2)
    out = os.path.join(os.path.dirname(os.path.abspath(path)), f"{spec['name']}.plan.json")
    with open(out, "w") as f:
        json.dump(plan, f, indent=1)
    print(f"{plan['scenario']}: {len(sc['incidents'])} incidents ({', '.join(spec['families'])})")
    print(f"{os.path.relpath(out, ROOT)}: {len(plan['cells'])} cells x {plan['sessions_per_cell']} sessions "
          f"= {len(plan['cells']) * plan['sessions_per_cell']} sessions")
    print(f"next: ./lab up --scenario {plan['scenario']} --wait --run-id <id>; "
          f"python3 -m netsim.exp.run {os.path.relpath(out, ROOT)} runs/<id>")


if __name__ == "__main__":
    main(sys.argv[1])
