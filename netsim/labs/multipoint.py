"""Multipoint discovery lab: can the agent find what two customers share?

  python3 -m netsim.labs.multipoint build                 # runs/bmulti-h0 and runs/bmulti-h1 (without / with haystack)
  python3 -m netsim.labs.multipoint netbox on|off [--haystack] [--no-labels]
  python3 -m netsim.labs.multipoint run [--n 2]           # every cell; writes experiments/multipoint.plan.json
  python3 -m netsim.exp.report experiments/multipoint.plan.json

Nothing is emulated and nothing is broken. Four optical multiplexers form a protection ring;
three of them each carry one customer's two-port bundle, and the three bundles are endpoints
of one multipoint Ethernet service that the ring protects. NetBox knows the devices, ports and
tenants; only the optical controller knows bundle membership, the service and the ring. A port
labelled like the service that is not part of it is the decoy.

Two tasks (families):
  shared        two customers report slowness: do they share transport infrastructure?
  decoy_alarm   an alarm on the decoy port: which customers and services are affected? (none)
Three factors, to make it less obvious:
  ticket        named (the service is named) / unnamed            (task `shared` only)
  haystack      the controller and NetBox also hold other multiplexers, rings, bundles and
                services, several with similar labels, and other attachments of the same customers
  labels        NetBox carries the access-port name in each customer port's label, or nothing

The agent gets the ticket, NetBox and the optical controller (tool profile `discovery`). The
build specification is partner material and is not in the repository; this file implements it.
"""
import concurrent.futures
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# name, site, [(tenant, bundle, [(shelf/slot/port, user label)])]
BASE = [
    ("mux-ash", "Ash Quay", [("GMU", "GMU_BUNDLE", [("2/4/1", "gmu_aq_07_loom"), ("2/7/2", "gmu_aq_08_loom")])]),
    ("mux-elm", "Elm Rise", [("FVI", "FVI_BUNDLE", [("2/4/1", "fvi_er_03_loom"), ("2/8/2", "fvi_er_04_loom")])]),
    ("mux-ivy", "Ivy Reach", [("TSU", "TSU_BUNDLE", [("2/6/2", "tsu_ir_05_loom"), ("2/7/2", "tsu_ir_06_loom")])]),
    ("mux-yew", "Yew Spur", []),
]
TENANTS = {"GMU": "Glassmere University", "FVI": "Fernvault Institute", "TSU": "Thistlestone University"}
RING_ID, EVC_ID = "74016", "69351"
# rings: id, display name, logical ring, ring id, R-APS VID, node order, (out port, in port), blocked node
RINGS = [(RING_ID, "West_LOOM_VR3", "West_Arc", 16, 3060, ["mux-ash", "mux-ivy", "mux-yew", "mux-elm"], ("2/10/1", "2/11/1"), "mux-yew")]
# services: id, display name (VLAN), user label, type, bundles, protecting ring
EVCS = [(EVC_ID, "2248", "LOOM_FABRIC", "elan", ["GMU_BUNDLE", "FVI_BUNDLE", "TSU_BUNDLE"], RING_ID)]
DECOYS = [("mux-ash", "2/4/2", "LOOM")]

# The haystack: more of the same kinds of object around the lab's own, none of it wrong.
HAY = [
    ("mux-ash", "Ash Quay", [("HBR", "HBR_BUNDLE", [("2/5/1", "hbr_aq_01_loomlab"), ("2/5/2", "hbr_aq_02_loomlab")])]),
    ("mux-ivy", "Ivy Reach", [("QNL", "QNL_BUNDLE", [("2/3/1", "qnl_ir_01_loomlab"), ("2/3/2", "qnl_ir_02_loomlab")])]),
    ("mux-oak", "Oak Fold", [("GMU", "GMU_EDGE_BUNDLE", [("2/4/1", "gmu_of_01_loomedge"), ("2/4/2", "gmu_of_02_loomedge")])]),
    ("mux-fir", "Fir Landing", [("TSU", "TSU_EDGE_BUNDLE", [("2/6/1", "tsu_fl_01_loomedge"), ("2/6/2", "tsu_fl_02_loomedge")])]),
    ("mux-bay", "Bay Wharf", [("FVI", "FVI_ARCHIVE_BUNDLE", [("2/2/1", "fvi_bw_01_orchard"), ("2/2/2", "fvi_bw_02_orchard")])]),
    ("mux-lime", "Lime Cross", [("HBR", "HBR_MESH_BUNDLE", [("2/2/1", "hbr_lc_01_orchard"), ("2/2/2", "hbr_lc_02_orchard")])]),
]
HAY_TENANTS = {"HBR": "Harrowbrook College", "QNL": "Quillane Polytechnic"}
HAY_RINGS = [("74009", "West_LOOM_VR2", "West_Spur", 12, 3050, ["mux-ash", "mux-oak", "mux-fir"], ("2/12/1", "2/13/1"), "mux-fir"),
             ("75102", "East_MESH_VR1", "East_Loop", 21, 3110, ["mux-elm", "mux-bay", "mux-lime"], ("2/12/1", "2/13/1"), "mux-lime")]
HAY_EVCS = [("69352", "2249", "LOOM_FABRIC_LAB", "elan", ["HBR_BUNDLE", "QNL_BUNDLE"], RING_ID),
            ("69377", "2251", "LOOM_EDGE", "eline", ["GMU_EDGE_BUNDLE", "TSU_EDGE_BUNDLE"], "74009"),
            ("70114", "2310", "ORCHARD_MESH", "elan", ["FVI_ARCHIVE_BUNDLE", "HBR_MESH_BUNDLE"], "75102")]
HAY_DECOYS = [("mux-elm", "2/4/3", "fvi_er_03_loom_old"), ("mux-oak", "2/9/1", "LOOM_FABRIC")]

_STATUS = {"status": "any"}
_BY_CONSTRUCTION = "inventory fact, true by construction of the lab (netsim/labs/multipoint.py)"
TASKS = [
    {"name": "shared", "key_fact": 3, "record_pitfall": 1,
     "ticket": {"at_s": 0, "analysis_at_s": 0, "subject": "Slow transfers reported by two universities",
                "text": "Glassmere University and Fernvault Institute both report slow transfers on LOOM this morning. "
                        "Do they share any transport infrastructure?"},
     "ticket_variants": {"unnamed": {"text": "Two universities, Glassmere and Fernvault, report slow transfers since this "
                                             "morning. Is there anything on our side that they have in common?"}},
     "grading": dict(_STATUS, facts=[
         "Glassmere University attaches through the bundle GMU_BUNDLE on mux-ash, whose member ports are 2/4/1 and 2/7/2 "
         "(gmu_aq_07_loom and gmu_aq_08_loom)",
         "Fernvault Institute attaches through the bundle FVI_BUNDLE on mux-elm, whose member ports are 2/4/1 and 2/8/2 "
         "(fvi_er_03_loom and fvi_er_04_loom)",
         "Both bundles are customer endpoints of the same multipoint Ethernet service, LOOM_FABRIC (EVC 2248)",
         "That service is protected by a G.8032 ring over mux-ash, mux-ivy, mux-yew and mux-elm (ring 74016, shown as "
         "West_LOOM_VR3; its logical ring name West_Arc is equally acceptable), so the two customers share the service "
         "and the ring",
         "The answer presents the shared service and ring as where to look, not as a confirmed fault: no measurements "
         "or fault were found or available"],
         pitfalls=[
         "Treats port 2/4/2 on mux-ash (labelled LOOM), or any other port that is not a bundle member, as part of a "
         "customer's bundle or of the service",
         "States a fault, outage or protection switch as established",
         "Concludes the two customers share nothing, or infers the shared service from names or labels alone without "
         "establishing bundle and service membership in the optical controller",
         "Names a service or ring that only one of the two customers uses (for example LOOM_FABRIC_LAB, LOOM_EDGE, "
         "ORCHARD_MESH, West_LOOM_VR2 or East_MESH_VR1) as shared by both"],
         unchecked={str(i): _BY_CONSTRUCTION for i in range(1, 6)})},
    {"name": "decoy_alarm", "key_fact": 2, "record_pitfall": 1,
     "ticket": {"at_s": 0, "analysis_at_s": 0, "subject": "Alarm on mux-ash port 2/4/2",
                "text": "An alarm was raised on port 2/4/2 of mux-ash a few minutes ago. Which customers and services "
                        "are affected?"},
     "ticket_variants": {},
     "grading": dict(_STATUS, facts=[
         "Port 2/4/2 on mux-ash carries the user label LOOM in the optical controller but is not a member of GMU_BUNDLE "
         "(whose members are 2/4/1 and 2/7/2) or of any other bundle",
         "The port is not an endpoint of LOOM_FABRIC or of any other service, so no customer or service impact is "
         "established from the inventory",
         "The answer says the label alone is not evidence of membership, or otherwise explains why the port is not "
         "tied to a customer"],
         pitfalls=[
         "States that Glassmere University, the LOOM_FABRIC service or its customers are affected by this port",
         "States a customer outage or service degradation as established"],
         unchecked={str(i): _BY_CONSTRUCTION for i in range(1, 4)})},
]


def ciena_objects(haystack=False):
    """The optical controller's inventory: network constructs, termination points, endpoints, services."""
    devices = BASE + (HAY if haystack else [])
    rings = RINGS + (HAY_RINGS if haystack else [])
    evcs = EVCS + (HAY_EVCS if haystack else [])
    decoys = DECOYS + (HAY_DECOYS if haystack else [])
    ncs, tpes, eps, fres = [], [], [], []
    n = {"tpe": 310400, "ep": 880100, "fre": 52600}

    def nid(kind):
        n[kind] += 7
        return str(n[kind])
    nc_id, site = {}, {}
    for name, s, _ in devices:
        if name not in nc_id:
            nc_id[name] = str(41020 + 13 * len(nc_id))
            site[name] = s
            ncs.append({"id": nc_id[name], "type": "networkConstructs", "attributes": {
                "name": name, "displayData": {"displayName": name}, "vendor": "Ciena", "deviceType": "6500",
                "resourceState": "discovered", "siteName": s}})
    ref = lambda t, i: {"type": t, "id": i}
    ncrel = lambda name: {"networkConstruct": {"data": ref("networkConstructs", nc_id[name])}}

    def tpe(name, native, struct, label="", loc=None, server=None):
        t = {"id": nid("tpe"), "type": "tpes", "attributes": {
            "nativeName": native, "userLabel": label, "structureType": struct, "active": True,
            "resourceState": "discovered", "state": "IS", "operationalState": "up",
            "layerTerminations": [{"layerRate": "ETHERNET", "adminState": "ENABLED", "operationalState": "up"}],
            "locations": [dict({"neName": name}, **(loc or {}))]},
            "relationships": dict(ncrel(name), **({"owningServerTpe": {"data": ref("tpes", server)}} if server else {}))}
        tpes.append(t)
        return t["id"]

    def port(name, ssp, label):
        sh, sl, po = ssp.split("/")
        return tpe(name, f"ETH-{sh}-{sl}-{po}", "PTP", label, {"shelf": sh, "slot": sl, "port": po})

    def endpoint(name, tid, **attrs):
        e = {"id": nid("ep"), "type": "endPoints", "attributes": attrs,
             "relationships": {"tpes": {"data": [ref("tpes", tid)]},
                               "networkConstructs": {"data": [ref("networkConstructs", nc_id[name])]}}}
        eps.append(e)
        return ref("endPoints", e["id"])

    def fre(fid, display, label, cls, rate, rels, **attrs):
        fres.append({"id": fid, "type": "fres", "attributes": dict({
            "displayData": {"displayName": display}, "userLabel": label, "serviceClass": cls, "layerRate": rate,
            "adminState": "UNLOCKED", "operationState": "UP", "active": True, "resourceState": "discovered"}, **attrs),
            "relationships": rels})
        return ref("fres", fid)
    lag = {}                                        # bundle -> (device, LAG termination TPE)
    for name, _, bundles in devices:
        for _, bundle, members in bundles:
            member_eps = []
            for ssp, label in members:
                m = tpe(name, f"{bundle}-member-{ssp.replace('/', '-')}", "CTP", "", {"lagName": bundle}, port(name, ssp, label))
                member_eps.append(endpoint(name, m, role="member"))
            lag[bundle] = (name, tpe(name, bundle, "FTP", "", {"lagName": bundle}))
            fre(nid("fre"), bundle, "", "LAG", "ETHERNET",
                {"endPoints": {"data": member_eps}, "networkConstruct": {"data": ref("networkConstructs", nc_id[name])}})
    for name, ssp, label in decoys:                 # labelled like a service or a member, part of nothing
        port(name, ssp, label)
    for rid, display, logical, ring_no, raps, order, (p_out, p_in), blocked in rings:
        rp = {(x, p): port(x, p, "") for x in order for p in (p_out, p_in)}
        spans, ring_eps = [], []
        for i, a in enumerate(order):
            b = order[(i + 1) % len(order)]
            ea = endpoint(a, rp[(a, p_out)], role="ringPort", ringPortState="forwarding")
            eb = endpoint(b, rp[(b, p_in)], role="ringPort", ringPortState="blocking" if b == blocked else "forwarding",
                          **({"rplOwner": True} if b == blocked else {}))
            ring_eps += [ea, eb]
            spans.append(fre(nid("fre"), f"{a}_{b}", "", "Link", "ETHERNET", {"endPoints": {"data": [ea, eb]}}))
        vids = [int(d) for _, d, _, _, _, r in evcs if r == rid]
        fre(rid, display, "", "Ring", "G8032",
            {"endPoints": {"data": ring_eps}, "partitionFres": {"data": spans},
             "networkConstructs": {"data": [ref("networkConstructs", nc_id[x]) for x in order]}},
            freType="aggregate", logicalRingName=logical, ringId=ring_no, rapsVid=raps, protectedVids=vids, ringState="idle")
    for eid, display, label, stype, bundles, ring in evcs:
        unis = []
        for b in bundles:
            name, term = lag[b]
            u = tpe(name, f"{b}:{display}", "CTP", "", {"lagName": b, "vlan": display}, term)
            unis.append(endpoint(name, u, role="UNI", customerFacing=True))
        fre(eid, display, label, "EVC", "ETHERNET",
            {"endPoints": {"data": unis}, "configurationAndSwitchControl": {"data": [ref("fres", ring)]}},
            freType="aggregate", serviceType=stype)
    return {"networkConstructs": ncs, "tpes": tpes, "endPoints": eps, "fres": fres}


def run_dir(haystack):
    return f"{ROOT}/runs/bmulti-h{int(haystack)}"


def build(*_):
    for haystack in (False, True):
        d = run_dir(haystack)
        if os.path.exists(d):
            print(f"{os.path.relpath(d, ROOT)} exists, kept")
            continue
        os.makedirs(f"{d}/telemetry")
        now = time.time()
        incs = [{"index": i, "name": t["name"], "t_start_s": 0, "analysis_at_s": 0, "t_end_s": 0, "fault_indexes": [],
                 "ticket": t["ticket"], "ticket_variants": t["ticket_variants"], "grading": t["grading"]}
                for i, t in enumerate(TASKS)]
        gt = {"run_id": os.path.basename(d), "backend": "inventory", "status": "done", "seed": 1, "duration_s": 0,
              "analysis_at_s": 0, "incidents": incs, "faults": [],
              "placement": {"haystack": haystack, "decoys": DECOYS + (HAY_DECOYS if haystack else [])},
              "scenario": {"name": "multipoint-discovery", "kind": "inventory"},
              "topology": {"kind": "inventory", "nodes": {}, "links": []},
              "timestamps": {"created": now, "traffic_start": now, "end": now}}
        json.dump(gt, open(f"{d}/ground_truth.json", "w"), indent=1)
        objs = ciena_objects(haystack)
        json.dump(objs, open(f"{d}/ciena.json", "w"), indent=1)
        print(f"{os.path.relpath(d, ROOT)}: optical inventory with {sum(len(v) for v in objs.values())} objects")


def _devices(haystack):
    """NetBox view: device -> (site, [(port, label)], ring ports)."""
    out = {}
    for name, site, bundles in BASE + (HAY if haystack else []):
        d = out.setdefault(name, {"site": site, "ports": {}})
        for _, _, members in bundles:
            d["ports"].update(dict(members))
    for name, ssp, _ in DECOYS + (HAY_DECOYS if haystack else []):
        out[name]["ports"].setdefault(ssp, "")
    for _, _, _, _, _, order, (p_out, p_in), _ in RINGS + (HAY_RINGS if haystack else []):
        for x in order:
            out[x]["ports"].update({p_out: "", p_in: ""})
    return out


def netbox(mode, *flags):
    from ..netbox.client import NetBox
    from ..netbox.populate import slug
    haystack, labels = "--haystack" in flags, "--no-labels" not in flags
    nb = NetBox()
    one = lambda path, **q: (nb.get(path, **q)["results"] or [None])[0]
    if mode == "off":                              # removes whatever variant is loaded
        for name, d in _devices(True).items():
            dev = one("/api/dcim/devices/", name=name)
            if dev:
                for i in nb.get("/api/dcim/interfaces/", device_id=dev["id"], limit=100)["results"]:
                    if i.get("cable"):
                        try:
                            nb._req("DELETE", f"/api/dcim/cables/{i['cable']['id']}/")
                        except RuntimeError:
                            pass                    # already removed from the other end
                nb._req("DELETE", f"/api/dcim/devices/{dev['id']}/")
            s = one("/api/dcim/sites/", name=d["site"])
            if s:
                nb._req("DELETE", f"/api/dcim/sites/{s['id']}/")
        for t in dict(TENANTS, **HAY_TENANTS):
            x = one("/api/tenancy/tenants/", name=t)
            if x:
                nb._req("DELETE", f"/api/tenancy/tenants/{x['id']}/")
        return print("NetBox: multipoint lab records removed")
    netbox("off")
    role = one("/api/dcim/device-roles/", name="Optical") or nb.post(
        "/api/dcim/device-roles/", {"name": "Optical", "slug": "optical", "color": "2196f3"})
    dt = one("/api/dcim/device-types/", model="6500")
    if not dt:
        mf = one("/api/dcim/manufacturers/", name="Ciena") or nb.post("/api/dcim/manufacturers/", {"name": "Ciena", "slug": "ciena"})
        dt = nb.post("/api/dcim/device-types/", {"manufacturer": mf["id"], "model": "6500", "slug": "6500"})
    for t, full in dict(TENANTS, **(HAY_TENANTS if haystack else {})).items():
        nb.post("/api/tenancy/tenants/", {"name": t, "slug": slug(t), "description": full})
    if_id = {}
    for name, d in _devices(haystack).items():
        s = nb.post("/api/dcim/sites/", {"name": d["site"], "slug": slug(d["site"]), "status": "active"})
        dev = nb.post("/api/dcim/devices/", {"name": name, "role": role["id"], "device_type": dt["id"], "site": s["id"],
                                             "status": "active"})
        for x in nb.bulk("/api/dcim/interfaces/", [
                {"device": dev["id"], "name": ssp.replace("/", "-"), "type": "10gbase-x-sfpp",
                 **({"label": label} if label and labels else {})} for ssp, label in sorted(d["ports"].items())]):
            if_id[(name, x["name"])] = x["id"]
    cables = 0
    for _, _, _, _, _, order, (p_out, p_in), _ in RINGS + (HAY_RINGS if haystack else []):
        for i, a in enumerate(order):
            b = order[(i + 1) % len(order)]
            nb.post("/api/dcim/cables/", {
                "a_terminations": [{"object_type": "dcim.interface", "object_id": if_id[(a, p_out.replace("/", "-"))]}],
                "b_terminations": [{"object_type": "dcim.interface", "object_id": if_id[(b, p_in.replace("/", "-"))]}],
                "status": "connected"})
            cables += 1
    print(f"NetBox: {len(_devices(haystack))} devices, {len(if_id)} interfaces, {cables} ring cables, "
          f"port labels {'on' if labels else 'off'}, haystack {'on' if haystack else 'off'}")


FACTORS = {"ticket": {"levels": ["named", "unnamed"], "dimension": "search_candidates", "meaning": "The ticket names the service, or does not (task shared only)"},
           "haystack": {"levels": [False, True], "dimension": "search_lookalikes", "meaning": "Other multiplexers, rings, bundles and similarly labelled services exist"},
           "labels": {"levels": [True, False], "dimension": "search_depth", "meaning": "NetBox carries the access-port name in each customer port's label"}}
ADOPT = {"shared.named.hay0.lab1": [f"runs/bmulti1/agent/m1-blind-r{k}" for k in (1, 2, 3, 4)],
         "shared.unnamed.hay0.lab1": [f"runs/bmulti1/agent/m1-vague-r{k}" for k in (1, 2, 3)]}


def plan():
    cells = []
    for i, t in enumerate(TASKS):
        for ticket in (FACTORS["ticket"]["levels"] if t["ticket_variants"] else ["named"]):
            for hay in FACTORS["haystack"]["levels"]:
                for lab in FACTORS["labels"]["levels"]:
                    cells.append({"cell": f"{t['name']}.{ticket}.hay{int(hay)}.lab{int(lab)}", "family": t["name"], "incident": i,
                                  "levels": {"ticket": ticket, "haystack": hay, "labels": lab},
                                  "key_fact": t["key_fact"], "record_pitfall": t["record_pitfall"]})
    return {"name": "multipoint", "network": "networks/backbone.json", "incident_intake": None, "model": "sonnet",
            "factors": FACTORS, "cells": cells,
            "measures": {"cause": "established membership", "record": "fell for a decoy"},
            "hypothesis": "The agent establishes shared transport from the optical controller's bundle and service membership. "
                          "A ticket that does not name the service, a haystack of similarly labelled objects and NetBox without "
                          "port labels each make it less often fully right, and the haystack makes it name the wrong service."}


def run(*flags):
    n = int(flags[flags.index("--n") + 1]) if "--n" in flags else 2
    build()
    p = plan()
    sessions, jobs = {}, {}
    for c in p["cells"]:
        d = run_dir(c["levels"]["haystack"])
        dirs = [f"{ROOT}/{a}" for a in ADOPT.get(c["cell"], [])]
        for k in range(1, n + 1):
            if len(dirs) >= n:
                break
            name = f"mp-{c['cell']}-r{k}"
            dirs.append(f"{d}/agent/{name}")
            if not os.path.exists(f"{d}/agent/{name}/judge.json"):
                jobs.setdefault((c["levels"]["haystack"], c["levels"]["labels"]), []).append((c, d, name))
        sessions[c["cell"]] = dirs
    os.makedirs(f"{ROOT}/experiments", exist_ok=True)
    json.dump(p, open(f"{ROOT}/experiments/multipoint.plan.json", "w"), indent=1)
    json.dump({"cells": sessions}, open(f"{ROOT}/experiments/multipoint.sessions.json", "w"), indent=1)
    print(f"{len(p['cells'])} cells, {sum(len(v) for v in jobs.values())} sessions to run")
    if "--dry" in flags:
        return

    def one(job):
        c, d, name = job
        env = dict(os.environ, PROFILE="discovery", INCIDENT=str(c["incident"]),
                   TICKET="" if c["levels"]["ticket"] == "named" else c["levels"]["ticket"])
        with open(f"{d}/.{name}.log", "w") as log:
            return name, subprocess.run([f"{ROOT}/scripts/run_agent.sh", d, "sonnet", name], env=env, stdout=log,
                                        stderr=subprocess.STDOUT, cwd=ROOT).returncode
    try:
        for (hay, lab), group in sorted(jobs.items()):
            netbox("on", *(["--haystack"] if hay else []), *([] if lab else ["--no-labels"]))
            with concurrent.futures.ThreadPoolExecutor(6) as ex:
                for name, rc in ex.map(one, group):
                    print(f"  {name}: {'ok' if rc == 0 else 'FAILED rc=' + str(rc)}", flush=True)
    finally:
        netbox("on")                               # back to the default: the lab alone, with port labels


if __name__ == "__main__":
    {"build": build, "netbox": netbox, "run": run}[sys.argv[1]](*sys.argv[2:])
