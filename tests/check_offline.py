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
sys.exit(1 if failures else 0)
