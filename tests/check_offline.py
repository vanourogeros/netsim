#!/usr/bin/env python3
"""Offline checks (no lab needed): every scenario builds and validates, every
network fault produces commands to apply and revert, lab files are written.

  python3 tests/check_offline.py
"""
import glob
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from netsim.emu import background as B, faults as F, topo as T   # noqa: E402

failures = 0
for path in sorted(glob.glob("scenarios/*.json")):
    sc = json.load(open(path))
    try:
        topo = T.build(sc)
        from netsim.emu.run import expand_incidents
        expand_incidents(sc)
        faults = sc.get("faults", []) + B.generate(sc, topo, 1)
        F.validate(faults, topo)
        T.write_lab(topo, sc, tempfile.mkdtemp())
        inj = F.Injector(topo, sc, {"faults": [dict(f, index=i) for i, f in enumerate(faults)]},
                         None, lambda *_: None, lambda: None)
        for f in inj.gt["faults"]:
            if f["type"] in F.NETWORK | F.NOISE:
                assert inj._commands(f, True), f"{f['type']}: no apply commands"
                if f["type"] not in F.ONE_SHOT:
                    assert inj._commands(f, False), f"{f['type']}: no revert commands"
        nb = sum(1 for f in faults if f.get("background"))
        print(f"ok   {path}: {len(topo['nodes'])} nodes, {len(faults) - nb} faults, {nb} background")
    except Exception as e:
        failures += 1
        print(f"FAIL {path}: {e!r}")


# the shared timeline of record-only routers: same seed, same story; both ends derived from it
def _timeline_check():
    from netsim.sim import inventory, timeline, simlogs
    sc = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scenarios", "backbone-small.json")))
    topo = T.build(sc)
    inv = inventory.build(topo, 1)
    cp = [h for h in inv["zabbix_hosts"] if h["enabled"]]
    rr = [(k, n["loopback"]) for k, n in sorted(topo["nodes"].items()) if n.get("reflector")]
    a = timeline.Timeline(cp, rr, 1, 1000.0, 4600.0)
    b = timeline.Timeline(cp, rr, 1, 1000.0, 4600.0)
    assert a.describe() == b.describe(), "timeline is not deterministic"
    assert a.describe() != timeline.Timeline(cp, rr, 2, 1000.0, 4600.0).describe(), "timeline ignores the seed"
    assert len({h["loopback"] for h in cp}) == len(cp) and len({(h["pe"], h["pe_if"]) for h in cp}) == len(cp)
    for e in a.events:
        if e["kind"] in ("line_down", "flap", "reboot"):
            mid = (e["start"] + e["end"]) / 2
            assert not a.line_up(e["cpe"], mid) and a.traffic(e["cpe"], mid) == (0.0, 0.0)
            assert not a.igp_up(e["cpe"], mid)
            assert a.line_up(e["cpe"], e["end"] + 0.01)
    logs = simlogs.records(a)
    assert logs == sorted(logs, key=lambda r: r["ts"]) and all(r["ts"] >= a.t0 for r in logs)
    print(f"ok   shared timeline: {len(a.events)} events over an hour for {len(cp)} record-only routers, {len(logs)} log lines")


try:
    _timeline_check()
except AssertionError as e:
    failures += 1
    print('FAIL shared timeline:', e)
sys.exit(1 if failures else 0)
