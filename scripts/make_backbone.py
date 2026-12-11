#!/usr/bin/env python3
"""Write a Belnet-sized variant of a backbone incident scenario: 44 routers at 27
sites (12 with one router, 13 with two, 2 with three), 78 IS-IS router pairs with
most routers at two neighbours and a few hubs, three route reflectors, and
filler customers whose CPEs land mostly on a few routers.

  scripts/make_backbone.py scenarios/backbone-case01-failover-mtu.json [--fillers 14]
"""
import copy
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from netsim.emu import topo as T   # noqa: E402

src = sys.argv[1]
fillers = int(sys.argv[sys.argv.index("--fillers") + 1]) if "--fillers" in sys.argv else 14
sc = json.load(open(src))
small = T.build(sc)
rng = random.Random(44)
big = copy.deepcopy(sc)
big["name"] = sc["name"] + "-44"
big["variant_of"] = sc["name"]
big["backbone"] = {"routers": 44, "chords": 34, "hubs": 6, "reflectors": 3,
                   "site_sizes": [1] * 12 + [2] * 13 + [3] * 2}
# the incident customer keeps its shape, on routers at different sites
big["customers"][0]["sites"][0]["attach"] = ["bb14", "bb21"]
big["customers"][0]["sites"][1]["attach"] = ["bb37"]
big["customers"] = big["customers"][:1]
busy = ["bb09", "bb13", "bb14", "bb44", "bb10", "bb29"]            # CPE-heavy routers
for k in range(fillers):
    sites = [{"cpes": 1, "attach": [rng.choice(busy) if rng.random() < 0.6 else f"bb{rng.randrange(1, 45):02d}"]}
             for _ in range(rng.choice((1, 1, 2)))]
    big["customers"].append({"name": f"cust{chr(98 + k)}", "sites": sites})
# re-point the incident's faults at the same roles in the new topology
new = T.build(big)
def remap(target):
    node, _, ifn = target.partition(":")
    o = small["nodes"][node]
    if o["role"] == "backbone" and ifn:            # backbone side of a CPE line: find the CPE it faced
        cpe, cif = o["interfaces"][ifn]["peer"], o["interfaces"][ifn]["peer_if"]
        i = new["nodes"][cpe]["interfaces"][cif]
        return f"{i['peer']}:{i['peer_if']}"
    return target
renames = {}
for f in big["faults"] + [f for inc in big.get("incidents", []) for f in inc["faults"]]:
    old_node = f["target"].split(":")[0]
    f["target"] = remap(f["target"])
    if f["target"].split(":")[0] != old_node:
        renames[old_node] = f["target"].split(":")[0]
def rename(x):          # ticket, rubric and description name the devices of the small network
    if isinstance(x, str):
        for a, z in renames.items():
            x = x.replace(a, z)
        return x
    if isinstance(x, list):
        return [rename(i) for i in x]
    if isinstance(x, dict):
        return {k: rename(v) for k, v in x.items()}
    return x
for key in ("ticket", "ticket_variants", "grading", "replicates"):
    if key in big:
        big[key] = rename(big[key])
for inc in big.get("incidents", []):
    for key in ("ticket", "ticket_variants", "grading"):
        if key in inc:
            inc[key] = rename(inc[key])
out = os.path.splitext(src)[0] + "-44.json"
json.dump(big, open(out, "w"), indent=2)
deg = sorted(sum(1 for i in n["interfaces"].values() if i["kind"] == "core") for n in new["nodes"].values() if n["role"] == "backbone")
print(out, "|", len(new["nodes"]), "nodes |", sum(1 for l in new["links"] if l["kind"] == "core"), "core router pairs |",
      "routers with two neighbours:", deg.count(2), "| max neighbours:", deg[-1], "| sites:",
      len({n["site"] for n in new["nodes"].values() if n["role"] == "backbone"}), "| CPEs:",
      sum(1 for n in new["nodes"].values() if n["role"] == "cpe"), "| fault targets:",
      [f["target"] for f in big["faults"] + [f for inc in big.get("incidents", []) for f in inc["faults"]]])
