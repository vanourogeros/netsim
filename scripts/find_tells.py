#!/usr/bin/env python3
"""Find "tells" in a hybrid world: estate-wide queries whose answers separate
emulated devices from simulated ones, so an agent could find the incident
site without reasoning about the incident.

  scripts/find_tells.py runs/<id> [--profile prod,no_cli,estate]      # static battery
  scripts/find_tells.py runs/<id> --session NAME                       # replay an agent session

Static battery: every metric name, every log program, flows, each without a
device filter. A query is a tell when
  ONLY-EMULATED  it returns data and all of it is from emulated devices
  NO-EMULATED    it returns data from simulated devices but none from emulated
                 gateways although both kinds should have it
  SHAPE          emulated and simulated series differ in label keys
Session replay: for each call the agent made without naming a device, which
share of the returned devices was emulated, and the first call that isolated
the incident's site.
"""
import argparse
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from netsim.agent.tools import ToolError   # noqa: E402
from netsim.sim.hybrid import HybridRun    # noqa: E402


def devices_in(res):
    out = collections.Counter()
    for it in res.get("items", res.get("devices", [])):
        d = it.get("device") or it.get("exporter")
        if d:
            out[d] += 1
    return out


def classify(run, res):
    devs = devices_in(res)
    emu = sum(v for d, v in devs.items() if d in run.emulated)
    sim = sum(v for d, v in devs.items() if d in run.estate.devices)
    return emu, sim, devs


def static(run):
    rows = []
    emu_gw = [d for d in run.emulated if run.topo["nodes"][d]["role"] == "gateway"]

    def check(label, res, expect_both=True):
        emu, sim, _ = classify(run, res)
        tag = "ok"
        if emu and not sim:
            tag = "ONLY-EMULATED"
        elif sim and not emu and expect_both and not res.get("truncated"):
            tag = "NO-EMULATED"
        rows.append((tag, label, emu, sim, bool(res.get("truncated"))))
    for m in run.list_metrics()["metrics"]:
        res = run.query_metrics(m["name"], latest_only=True, limit=1000)
        check(f"metric {m['name']}", res)
        keys = collections.defaultdict(set)
        for it in res["items"]:
            keys["emu" if it["device"] in run.emulated else "sim"].add(tuple(sorted(it["labels"])))
        if keys["emu"] and keys["sim"] and keys["emu"] != keys["sim"]:
            rows.append(("SHAPE", f"metric {m['name']} labels emulated {sorted(keys['emu'])} vs simulated {sorted(keys['sim'])}", 0, 0, False))
    progs = collections.Counter()
    for win in ("now-15m", "now-6h"):
        res = run.query_logs(start=win, limit=1000)
        progs.update(i["program"] for i in res["items"])
    recs, _ = run._stream("syslog")
    progs.update(r["program"] for r in recs)
    for p in sorted(progs):
        for win in ("now-15m", "now-6h"):
            res = run.query_logs(program=p, start=win, limit=1000)
            # per-device presence: do emulated gateways appear at all?
            emu, sim, devs = classify(run, res)
            tag = "ok"
            if emu and not sim:
                tag = "ONLY-EMULATED"
            elif sim and not emu and len(devs) > 0.3 * len(run.estate.devices) / 6:
                want = len(emu_gw) * sim / max(1, len(run.estate.devices))
                tag = "NO-EMULATED" if want >= 3 else "ok"
            rows.append((tag, f"logs program={p} {win}", emu, sim, bool(res.get("truncated"))))
    for win in ("now-15m", "now-6h"):
        check(f"flows {win}", run.query_flows(start=win, limit=1000))
    for sev in (3, 4):
        res = run.query_logs(max_severity=sev, start="now-15m", limit=1000)
        emu, sim, devs = classify(run, res)
        per_emu = emu / max(1, len(emu_gw))
        per_sim = sim / max(1, len(run.estate.devices))
        tag = "RATE" if per_sim and (per_emu / per_sim > 3 or per_emu / per_sim < 0.33) else "ok"
        rows.append((tag, f"logs severity<={sev} now-15m: lines per emulated gateway {per_emu:.2f} vs per simulated {per_sim:.2f}", emu, sim, bool(res.get("truncated"))))
    bad = [r for r in rows if r[0] != "ok"]
    print(f"{len(rows)} estate-wide queries checked, {len(bad)} tells")
    for tag, label, emu, sim, tr in bad:
        print(f"  {tag:14s} {label}  (emulated {emu}, simulated {sim}{', truncated' if tr else ''})")
    return len(bad)


def replay(run, run_dir, session, incident_sites):
    calls = [json.loads(l) for l in open(f"{run_dir}/agent/{session}/calls.jsonl")]
    inc = {d for d in run.emulated if run.topo["nodes"][d].get("site") in incident_sites}
    first = None
    print("seq tool                       emulated/simulated devices in result   note")
    for c in calls:
        if c["tool"] in ("get_ticket", "get_current_time", "list_metrics", "submit_diagnosis", "list_vtysh_commands"):
            continue
        named = any(d in json.dumps(c["args"]) for d in list(run.emulated) + ["aaa", "aab", "aac"])
        try:
            res = getattr(run, c["tool"])(**c["args"])
        except (ToolError, TypeError):
            continue
        emu, sim, devs = classify(run, res)
        note = ""
        if not named and emu and sim == 0:
            note = "TELL: unfiltered query returned only emulated devices"
        if first is None and (named or (devs and set(devs) <= inc)):
            first = c["seq"]
            note += f" <- first call on the incident site ({'named by the agent' if named else 'isolated by the query'})"
        if not named or note:
            print(f"{c['seq']:3d} {c['tool']:26s} {emu:5d} / {sim:<5d} {json.dumps(c['args'])[:70]:70s} {note}")
    return first


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--profile", default="prod,no_cli,estate")
    ap.add_argument("--session")
    ap.add_argument("--ticket", default="")
    a = ap.parse_intermixed_args()
    run = HybridRun(a.run_dir, profile=a.profile.split(","), ticket=a.ticket or None)
    if a.session:
        gt = json.load(open(f"{a.run_dir}/ground_truth.json"))
        base = gt["scenario"].get("variant_of") or gt["scenario"]["name"]
        rub = json.load(open(os.path.join(ROOT, "scenarios", f"{base}.json")))["grading"]
        sites = {run.topo["nodes"][c["device"]]["site"] for c in rub["causes"]}
        replay(run, a.run_dir, a.session, sites)
    else:
        sys.exit(1 if static(run) else 0)


if __name__ == "__main__":
    main()
