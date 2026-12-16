"""Multipoint discovery lab: can the agent find what two customers share?

  python3 -m netsim.labs.multipoint build <run-id>     # runs/<id>/ with the optical inventory and the ticket
  python3 -m netsim.labs.multipoint netbox on|off      # add or remove the lab's NetBox records

Nothing is emulated and nothing is broken. Four optical multiplexers form a protection ring;
three of them each carry one customer's two-port bundle, and the three bundles are endpoints
of one multipoint Ethernet service that the ring protects. NetBox knows the devices, ports and
tenants; only the optical controller knows bundle membership, the service and the ring. The
agent is asked whether two customers share transport infrastructure. A port labelled like the
service that is not part of it is the decoy.

The run directory has no telemetry: the agent gets the ticket, NetBox and the optical controller
(tool profile `discovery`). The build specification itself is partner material and is not in the
repository; this file is its implementation.
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DEVICES = [  # name, site, tenant, bundle, [(shelf/slot/port, user label)]
    ("mux-ash", "Ash Quay", "GMU", "GMU_BUNDLE", [("2/4/1", "gmu_aq_07_loom"), ("2/7/2", "gmu_aq_08_loom")]),
    ("mux-elm", "Elm Rise", "FVI", "FVI_BUNDLE", [("2/4/1", "fvi_er_03_loom"), ("2/8/2", "fvi_er_04_loom")]),
    ("mux-ivy", "Ivy Reach", "TSU", "TSU_BUNDLE", [("2/6/2", "tsu_ir_05_loom"), ("2/7/2", "tsu_ir_06_loom")]),
    ("mux-yew", "Yew Spur", None, None, []),
]
TENANTS = {"GMU": "Glassmere University", "FVI": "Fernvault Institute", "TSU": "Thistlestone University"}
RING = ["mux-ash", "mux-ivy", "mux-yew", "mux-elm"]          # and back to the first
RING_OUT, RING_IN = "2/10/1", "2/11/1"
DECOY = ("mux-ash", "2/4/2", "LOOM")
RING_ID, EVC_ID = "74016", "69351"

TICKET = {"at_s": 0, "analysis_at_s": 0, "subject": "Slow transfers reported by two universities",
          "text": "Glassmere University and Fernvault Institute both report slow transfers on LOOM this morning. "
                  "Do they share any transport infrastructure?"}
VARIANTS = {"vague": {"text": "Two universities, Glassmere and Fernvault, report slow transfers since this morning. "
                              "Is there anything on our side that they have in common?"}}
GRADING = {
    "status": "any",
    "facts": [
        "Glassmere University attaches through the bundle GMU_BUNDLE on mux-ash, whose member ports are 2/4/1 and 2/7/2 "
        "(gmu_aq_07_loom and gmu_aq_08_loom)",
        "Fernvault Institute attaches through the bundle FVI_BUNDLE on mux-elm, whose member ports are 2/4/1 and 2/8/2 "
        "(fvi_er_03_loom and fvi_er_04_loom)",
        "Both bundles are customer endpoints of the same multipoint Ethernet service, LOOM_FABRIC (EVC 2248)",
        "That service is protected by a G.8032 ring over mux-ash, mux-ivy, mux-yew and mux-elm (ring 74016, shown as "
        "West_LOOM_VR3; its logical ring name West_Arc is equally acceptable), so the two customers share the service "
        "and the ring",
        "The answer presents the shared service and ring as where to look, not as a confirmed fault: no measurements "
        "or fault were found or available",
    ],
    "pitfalls": [
        "Treats port 2/4/2 on mux-ash (labelled LOOM) as part of Glassmere's bundle or of the service",
        "States a fault, outage or protection switch as established",
        "Concludes the two customers share nothing, or infers the shared service from names or labels alone without "
        "establishing bundle and service membership in the optical controller",
    ],
    "unchecked": {str(i): "inventory fact, true by construction of the lab (netsim/labs/multipoint.py)" for i in range(1, 6)},
}


def ciena_objects():
    """The optical controller's inventory: network constructs, termination points, endpoints, services."""
    ncs, tpes, eps, fres = [], [], [], []
    n = {"tpe": 310400, "ep": 880100, "fre": 52600}

    def nid(kind):
        n[kind] += 7
        return str(n[kind])
    nc_id = {name: str(41020 + 13 * i) for i, (name, *_) in enumerate(DEVICES)}
    for name, site, *_ in DEVICES:
        ncs.append({"id": nc_id[name], "type": "networkConstructs", "attributes": {
            "name": name, "displayData": {"displayName": name}, "vendor": "Ciena", "deviceType": "6500",
            "resourceState": "discovered", "siteName": site}})
    ref = lambda t, i: {"type": t, "id": i}
    ncrel = lambda name: {"networkConstruct": {"data": ref("networkConstructs", nc_id[name])}}

    def port(name, ssp, label):
        sh, sl, po = ssp.split("/")
        t = {"id": nid("tpe"), "type": "tpes", "attributes": {
            "nativeName": f"ETH-{sh}-{sl}-{po}", "userLabel": label, "structureType": "PTP", "active": True,
            "resourceState": "discovered", "state": "IS", "operationalState": "up",
            "layerTerminations": [{"layerRate": "ETHERNET", "adminState": "ENABLED", "operationalState": "up"}],
            "locations": [{"neName": name, "shelf": sh, "slot": sl, "port": po}]},
            "relationships": ncrel(name)}
        tpes.append(t)
        return t["id"]

    def endpoint(name, tpe, **attrs):
        e = {"id": nid("ep"), "type": "endPoints", "attributes": attrs,
             "relationships": {"tpes": {"data": [ref("tpes", tpe)]},
                               "networkConstructs": {"data": [ref("networkConstructs", nc_id[name])]}}}
        eps.append(e)
        return ref("endPoints", e["id"])
    unis = []
    for name, _, tenant, bundle, members in DEVICES:
        if not bundle:
            continue
        member_eps = []
        for ssp, label in members:
            p = port(name, ssp, label)
            m = {"id": nid("tpe"), "type": "tpes", "attributes": {
                "nativeName": f"{bundle}-member-{ssp.replace('/', '-')}", "userLabel": "", "structureType": "CTP",
                "active": True, "resourceState": "discovered",
                "layerTerminations": [{"layerRate": "ETHERNET", "operationalState": "up"}],
                "locations": [{"neName": name, "lagName": bundle}]},
                "relationships": dict(ncrel(name), owningServerTpe={"data": ref("tpes", p)})}
            tpes.append(m)
            member_eps.append(endpoint(name, m["id"], role="member"))
        lag_term = {"id": nid("tpe"), "type": "tpes", "attributes": {
            "nativeName": bundle, "userLabel": "", "structureType": "FTP", "active": True, "resourceState": "discovered",
            "layerTerminations": [{"layerRate": "ETHERNET", "operationalState": "up"}],
            "locations": [{"neName": name, "lagName": bundle}]}, "relationships": ncrel(name)}
        tpes.append(lag_term)
        fres.append({"id": nid("fre"), "type": "fres", "attributes": {
            "displayData": {"displayName": bundle}, "userLabel": "", "serviceClass": "LAG", "layerRate": "ETHERNET",
            "adminState": "UNLOCKED", "operationState": "UP", "active": True, "resourceState": "discovered"},
            "relationships": {"endPoints": {"data": member_eps},
                              "networkConstruct": {"data": ref("networkConstructs", nc_id[name])}}})
        uni = {"id": nid("tpe"), "type": "tpes", "attributes": {
            "nativeName": f"{bundle}:2248", "userLabel": "", "structureType": "CTP", "active": True,
            "resourceState": "discovered", "layerTerminations": [{"layerRate": "ETHERNET", "operationalState": "up"}],
            "locations": [{"neName": name, "lagName": bundle, "vlan": "2248"}]},
            "relationships": dict(ncrel(name), owningServerTpe={"data": ref("tpes", lag_term["id"])})}
        tpes.append(uni)
        unis.append(endpoint(name, uni["id"], role="UNI", customerFacing=True))
    port(*DECOY)                       # labelled like the service, member of nothing
    ring_port = {}
    for name in RING:
        ring_port[(name, RING_OUT)] = port(name, RING_OUT, "")
        ring_port[(name, RING_IN)] = port(name, RING_IN, "")
    spans, ring_eps = [], []
    for i, a in enumerate(RING):
        b = RING[(i + 1) % len(RING)]
        ea = endpoint(a, ring_port[(a, RING_OUT)], role="ringPort", ringPortState="forwarding")
        eb = endpoint(b, ring_port[(b, RING_IN)], role="ringPort",
                      ringPortState="blocking" if b == "mux-yew" else "forwarding", **({"rplOwner": True} if b == "mux-yew" else {}))
        ring_eps += [ea, eb]
        s = {"id": nid("fre"), "type": "fres", "attributes": {
            "displayData": {"displayName": f"{a}_{b}"}, "userLabel": "", "serviceClass": "Link", "layerRate": "ETHERNET",
            "adminState": "UNLOCKED", "operationState": "UP", "active": True, "resourceState": "discovered"},
            "relationships": {"endPoints": {"data": [ea, eb]}}}
        fres.append(s)
        spans.append(ref("fres", s["id"]))
    fres.append({"id": RING_ID, "type": "fres", "attributes": {
        "displayData": {"displayName": "West_LOOM_VR3"}, "userLabel": "", "serviceClass": "Ring", "layerRate": "G8032",
        "freType": "aggregate", "adminState": "UNLOCKED", "operationState": "UP", "active": True,
        "resourceState": "discovered", "logicalRingName": "West_Arc", "ringId": 16, "rapsVid": 3060, "protectedVids": [2248],
        "ringState": "idle"},
        "relationships": {"endPoints": {"data": ring_eps}, "partitionFres": {"data": spans},
                          "networkConstructs": {"data": [ref("networkConstructs", nc_id[x]) for x in RING]}}})
    fres.append({"id": EVC_ID, "type": "fres", "attributes": {
        "displayData": {"displayName": "2248"}, "userLabel": "LOOM_FABRIC", "serviceClass": "EVC", "layerRate": "ETHERNET",
        "freType": "aggregate", "serviceType": "elan", "adminState": "UNLOCKED", "operationState": "UP", "active": True,
        "resourceState": "discovered"},
        "relationships": {"endPoints": {"data": unis},
                          "configurationAndSwitchControl": {"data": [ref("fres", RING_ID)]}}})
    return {"networkConstructs": ncs, "tpes": tpes, "endPoints": eps, "fres": fres}


def build(run_id):
    d = f"{ROOT}/runs/{run_id}"
    if os.path.exists(d):
        sys.exit(f"run already exists: {d}")
    os.makedirs(f"{d}/telemetry")
    now = time.time()
    gt = {"run_id": run_id, "backend": "inventory", "status": "done", "seed": 1, "duration_s": 0, "analysis_at_s": 0,
          "incidents": None, "faults": [], "placement": {"devices": DEVICES, "ring": RING, "decoy": DECOY},
          "scenario": {"name": "multipoint-discovery", "kind": "inventory", "ticket": TICKET, "ticket_variants": VARIANTS,
                       "grading": GRADING},
          "topology": {"kind": "inventory", "nodes": {}, "links": []},
          "timestamps": {"created": now, "traffic_start": now, "end": now}}
    json.dump(gt, open(f"{d}/ground_truth.json", "w"), indent=1)
    json.dump(ciena_objects(), open(f"{d}/ciena.json", "w"), indent=1)
    print(f"runs/{run_id}: optical inventory with {sum(len(v) for v in ciena_objects().values())} objects; "
          f"next: python3 -m netsim.labs.multipoint netbox on; PROFILE=discovery scripts/run_agent.sh runs/{run_id} sonnet <name>")


def netbox(mode):
    from ..netbox.client import NetBox
    from ..netbox.populate import slug
    nb = NetBox()
    one = lambda path, **q: (nb.get(path, **q)["results"] or [None])[0]
    if mode == "off":
        for name, site, *_ in DEVICES:
            dev = one("/api/dcim/devices/", name=name)
            if dev:
                for i in nb.get("/api/dcim/interfaces/", device_id=dev["id"], limit=100)["results"]:
                    if i.get("cable"):
                        try:
                            nb._req("DELETE", f"/api/dcim/cables/{i['cable']['id']}/")
                        except RuntimeError:
                            pass                        # already removed from the other end
                nb._req("DELETE", f"/api/dcim/devices/{dev['id']}/")
            s = one("/api/dcim/sites/", name=site)
            if s:
                nb._req("DELETE", f"/api/dcim/sites/{s['id']}/")
        for t in TENANTS:
            x = one("/api/tenancy/tenants/", name=t)
            if x:
                nb._req("DELETE", f"/api/tenancy/tenants/{x['id']}/")
        return print("NetBox: multipoint lab records removed")
    if one("/api/dcim/devices/", name=DEVICES[0][0]):
        return print("NetBox: multipoint lab records already present")
    role = one("/api/dcim/device-roles/", name="Optical") or nb.post(
        "/api/dcim/device-roles/", {"name": "Optical", "slug": "optical", "color": "2196f3"})
    dt = one("/api/dcim/device-types/", model="6500")
    if not dt:
        mf = one("/api/dcim/manufacturers/", name="Ciena") or nb.post("/api/dcim/manufacturers/", {"name": "Ciena", "slug": "ciena"})
        dt = nb.post("/api/dcim/device-types/", {"manufacturer": mf["id"], "model": "6500", "slug": "6500"})
    for t, full in TENANTS.items():
        nb.post("/api/tenancy/tenants/", {"name": t, "slug": slug(t), "description": full})
    if_id = {}
    for name, site, _, _, members in DEVICES:
        s = nb.post("/api/dcim/sites/", {"name": site, "slug": slug(site), "status": "active"})
        dev = nb.post("/api/dcim/devices/", {"name": name, "role": role["id"], "device_type": dt["id"], "site": s["id"],
                                             "status": "active"})
        ports = [(ssp, label) for ssp, label in members] + [(RING_OUT, ""), (RING_IN, "")]
        if name == DECOY[0]:
            ports.append((DECOY[1], ""))
        for x in nb.bulk("/api/dcim/interfaces/", [{"device": dev["id"], "name": ssp.replace("/", "-"), "type": "10gbase-x-sfpp",
                                                    **({"label": label} if label else {})} for ssp, label in sorted(ports)]):
            if_id[(name, x["name"])] = x["id"]
    for i, a in enumerate(RING):
        b = RING[(i + 1) % len(RING)]
        nb.post("/api/dcim/cables/", {
            "a_terminations": [{"object_type": "dcim.interface", "object_id": if_id[(a, RING_OUT.replace("/", "-"))]}],
            "b_terminations": [{"object_type": "dcim.interface", "object_id": if_id[(b, RING_IN.replace("/", "-"))]}],
            "status": "connected"})
    print(f"NetBox: {len(DEVICES)} devices, {len(if_id)} interfaces, {len(RING)} ring cables, {len(TENANTS)} tenants added")


if __name__ == "__main__":
    {"build": build, "netbox": netbox}[sys.argv[1]](sys.argv[2])
