"""Check a network description (docs/network_description.md): what is given, what is open.

  python3 -m netsim.exp.network networks/<name>.json

Input   one network description
Output  per section, how many fields are given; then each open field with the difficulty
        dimension it affects, so it is clear what the testbed assumed where nothing was said
        and what an experiment could sweep.
"""
import json
import sys

AFFECTS = {  # field -> dimension (netsim/exp/dimensions.py)
    "ownership.unmanaged": "directness", "tools.does_not_know": "directness",
    "tools.staleness": "contradiction", "tools.naming": "search_depth", "tools.limits": "tool_friction",
    "background.alarms_opened_per_day": "search_lookalikes", "background.open_problems": "search_lookalikes",
    "background.chronic_flappers": "search_lookalikes", "background.share_down_normally": "search_lookalikes",
    "background.log_lines_per_day": "search_lookalikes", "background.history_available": "timing",
    "scale.devices_on_record": "search_candidates", "scale.interfaces_on_record": "search_candidates",
    "structure.customers": "search_candidates", "structure.sites": "search_candidates",
}
SECTIONS = ("structure", "ownership", "design", "tools", "background", "scale")


def fields(d):
    """[(dotted name, value)] of every leaf; list entries are folded per key."""
    out = []
    for sec in SECTIONS:
        v = d.get(sec)
        rows = v if isinstance(v, list) else [v or {}]
        keys = {}
        for r in rows:
            for k, x in r.items():
                keys.setdefault(k, []).append(x)
        for k, xs in keys.items():
            if k in ("name", "role", "what"):
                continue
            given = [x for x in xs if x not in (None, "", [])]
            out.append((f"{sec}.{k}", len(given), len(xs)))
    return out


def main(path):
    d = json.load(open(path))
    fs = fields(d)
    print(d.get("id") or path)
    for sec in SECTIONS:
        mine = [(n, g, t) for n, g, t in fs if n.startswith(sec + ".")]
        print(f"  {sec:<11} {sum(g for _, g, _ in mine)} of {sum(t for _, _, t in mine)} values given")
    opens = [(n, g, t) for n, g, t in fs if g < t]
    if opens:
        print("  open (the testbed's default applies; can be swept):")
        for n, g, t in opens:
            print(f"    {n:<34} {t - g} of {t} missing" + (f"   affects {AFFECTS[n]}" if n in AFFECTS else ""))


if __name__ == "__main__":
    main(sys.argv[1])
