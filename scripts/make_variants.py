#!/usr/bin/env python3
"""Derive difficulty variants of an incident scenario (same faults, same rubric):

  -noise        production-like background (tunnels down, flapping and lossy
                standby lines, log chatter); see netsim/emu/background.py
  -scale-noise  plus EXTRA more sites (2/3 HA pairs, some with an inactive second
                line), hub-and-spoke to the hubs and regional meshes of 4 sites
  -big          the incident's own size: BIG more emulated sites, all tunnelled to the
                hub and to the incident sites (aaa, aab become regional hubs), so the
                incident gateway has dozens of real peers; background noise on
  -long-decoy   scale + noise + decoys, with LEAD seconds of history before the
                incident (incident faults, ticket and analysis time shifted)

  scripts/make_variants.py scenarios/sdwan-case01-ha-exstart.json [--extra 12]
"""
import argparse
import copy
import json
import os
import string

NOISE = {"tunnel_down_frac": 0.08, "flapping_lines_frac": 0.1, "flap_period_s": 60, "flap_down_s": 12,
         "lossy_lines": 1, "lossy_loss_pct": 30, "log_noise": True, "until_s": 240}


def names(existing, n):
    out = []
    for a in string.ascii_lowercase[1:]:
        for b in string.ascii_lowercase:
            for c in string.ascii_lowercase:
                s = f"{a}{b}{c}"
                if s not in existing and len(out) < n:
                    out.append(s)
    return out


def scale(sc, extra):
    sc = copy.deepcopy(sc)
    existing = {s["name"] for s in sc["sites"]}
    new = names(existing | {"hq"}, extra)
    for i, nm in enumerate(new):
        site = {"name": nm, "ha": i % 3 != 2, "lines": 1}
        if i % 3 == 2 and i % 2 == 0:
            site.update(lines=2, inactive_lines=[2])
        sc["sites"].append(site)
    # new partitions are appended, so the original tunnels keep their numbers (and
    # the incident's fault targets stay valid)
    hub = next(p for p in sc["partitions"] if p["shape"] == "hub_spoke" and p.get("line", 1) == 1)
    sc["partitions"].append(dict(hub, name=hub["name"] + "-2", spokes=new))
    for g in range(0, len(new), 4):
        sc["partitions"].append({"name": f"region-{g // 4 + 1}-mesh", "shape": "mesh",
                                 "sites": new[g:g + 4], "line": 1, "cost": 150})
    two = [s["name"] for s in sc["sites"] if s.get("lines", 1) > 1 and s["name"] in new]
    if two:
        sec = next((p for p in sc["partitions"] if p.get("line") == 2), None)
        if sec:
            sc["partitions"].append(dict(sec, name=sec["name"] + "-2", spokes=two))
    return sc


def big(base, n):
    """More emulated sites around the incident: every new site has tunnels to the
    hub and to both incident-region sites. Interface-level faults on a gateway's
    tunnels are extended to all of its tunnels, so the incident stays the same."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from netsim.emu import topo as T
    sc = copy.deepcopy(base)
    old = T.build(sc)
    existing = {s["name"] for s in sc["sites"]}
    new = names(existing | {"hq"}, n)
    for i, nm in enumerate(new):
        sc["sites"].append({"name": nm, "ha": i % 4 != 3, "lines": 1})
    hub = next(p for p in sc["partitions"] if p["shape"] == "hub_spoke" and p.get("line", 1) == 1)
    sc["partitions"].append(dict(hub, name=hub["name"] + "-2", spokes=new))
    mesh = next(p for p in sc["partitions"] if p["shape"] == "mesh")
    sc["partitions"].append({"name": "district", "shape": "hub_spoke", "hubs": list(mesh["sites"]),
                             "spokes": new, "line": 1, "cost": 150})
    topo = T.build(sc)
    extra = []
    for f in sc["faults"]:
        node, _, ifn = f["target"].partition(":")
        if f["type"] in ("proto_drop", "if_mtu") and old["nodes"][node]["interfaces"].get(ifn, {}).get("kind") == "tunnel":
            have = {x["target"] for x in sc["faults"] + extra if x["type"] == f["type"]}
            for i2, x in topo["nodes"][node]["interfaces"].items():
                if x["kind"] == "tunnel" and f"{node}:{i2}" not in have:
                    extra.append(dict(copy.deepcopy(f), target=f"{node}:{i2}"))
    sc["faults"] += extra
    sc["background"] = dict(NOISE)
    return sc


def long_decoy(base, extra, lead):
    sc = scale(base, extra)
    for f in sc["faults"]:
        f["at_s"] += lead
    t = sc["ticket"]
    t["at_s"] += lead
    if "analysis_at_s" in t:
        t["analysis_at_s"] += lead
    end = max(t.get("analysis_at_s", t["at_s"]), max(f["at_s"] + (f.get("duration_s") or 0) for f in sc["faults"]))
    sc["background"] = dict(NOISE, decoys=True, decoy_window_s=[60, lead - 60], until_s=end + 120)
    sc["recommended_duration_s"] = end + 30
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("--extra", type=int, default=12)
    ap.add_argument("--lead", type=int, default=1500)
    ap.add_argument("--big", type=int, default=24)
    a = ap.parse_args()
    base = json.load(open(a.scenario))
    stem = os.path.splitext(a.scenario)[0]
    for suffix, sc in (("noise", dict(copy.deepcopy(base), background=NOISE)),
                       ("scale-noise", dict(scale(base, a.extra), background=NOISE)),
                       ("long-decoy", long_decoy(base, a.extra, a.lead)),
                       ("big", big(base, a.big))):
        sc["name"] = f"{base['name']}-{suffix}"
        sc["variant_of"] = base["name"]
        path = f"{stem}-{suffix}.json"
        with open(path, "w") as f:
            json.dump(sc, f, indent=2)
        print(path)


if __name__ == "__main__":
    main()
