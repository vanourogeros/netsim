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
    "tools.time_behaviour": "timing", "tools.setting_applied_to": "directness",
    "background.alarms_opened_per_day": "search_lookalikes", "background.open_problems": "search_lookalikes",
    "background.chronic_flappers": "search_lookalikes", "background.share_down_normally": "search_lookalikes",
    "background.log_lines_per_day": "search_lookalikes", "background.history_available": "timing",
    "scale.devices_on_record": "search_candidates", "scale.interfaces_on_record": "search_candidates",
    "structure.customers": "search_candidates", "structure.sites": "search_candidates",
}
SECTIONS = ("structure", "ownership", "design", "tools", "access", "background", "scale")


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
            if k in ("name", "role", "what", "mcp_tools", "endpoint", "auth"):
                continue
            given = [x for x in xs if x not in (None, "", [])]
            out.append((f"{sec}.{k}", len(given), len(xs)))
    return out


SPEC_VERSION = 1      # raise when a field is renamed or removed; adding an optional field does not need it


def unknown_fields(d, template_path):
    """Fields this file has that the current template does not: written for another version, or misspelt."""
    import os
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    tpl = json.load(open(os.path.join(root, template_path)))
    out = []
    for k, v in d.items():
        if k not in tpl:
            out.append(k)
        elif isinstance(v, dict) and isinstance(tpl[k], dict):
            out += [f"{k}.{x}" for x in v if x not in tpl[k]]
        elif isinstance(v, list) and v and isinstance(v[0], dict) and tpl[k] and isinstance(tpl[k][0], dict):
            out += sorted({f"{k}.{x}" for item in v for x in item if x not in tpl[k][0]})
    return out


def main(path):
    d = json.load(open(path))
    fs = fields(d)
    print(f"{d.get('id') or path} (specification version {d.get('spec_version', 'not stated')}, checker knows {SPEC_VERSION})")
    extra = unknown_fields(d, "networks/template.json")
    if extra:
        print(f"  not in the current template: {', '.join(extra)}")
    for sec in SECTIONS:
        mine = [(n, g, t) for n, g, t in fs if n.startswith(sec + ".")]
        print(f"  {sec:<11} {sum(g for _, g, _ in mine)} of {sum(t for _, _, t in mine)} values given")
    # the tools the specification names must be the tools the tool server really offers
    prof = (d.get("access") or {}).get("tool_profile")
    named = [t for tool in d.get("tools", []) for t in tool.get("mcp_tools") or []]
    if prof and named:
        import glob
        import os
        from ..agent.mcp_server import Server
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        kind = "backbone" if "belnet" in prof else "sdwan"
        run = next((os.path.dirname(g) for g in sorted(glob.glob(f"{root}/runs/*/ground_truth.json"))
                    if json.load(open(g)).get("topology", {}).get("kind") == kind and os.path.isdir(os.path.dirname(g) + "/telemetry")), None)
        if run:
            import shutil
            srv = Server(run, session="spec-check", now_s=1, profile=prof.split(","))
            offered = {t[0] for t in srv.tools}
            srv.calls.close()
            shutil.rmtree(srv.out, ignore_errors=True)        # the scratch session this check created
            missing, extra = sorted(set(named) - offered), sorted(offered - set(named))
            print(f"  tool names  {len(named)} named, {len(offered)} offered by profile {prof}"
                  + (f"; NOT OFFERED: {missing}" if missing else "") + (f"; offered but not in the specification: {extra}" if extra else "; they match"))
    opens = [(n, g, t) for n, g, t in fs if g < t]
    if opens:
        print("  open (the testbed's default applies; can be swept):")
        for n, g, t in opens:
            print(f"    {n:<34} {t - g} of {t} missing" + (f"   affects {AFFECTS[n]}" if n in AFFECTS else ""))


if __name__ == "__main__":
    main(sys.argv[1])
