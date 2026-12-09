"""Fill NetBox with the inventory of one run: emulated and simulated devices alike.

  python3 -m netsim.netbox.populate runs/<id> [--estate 250]

Records are the *intended* inventory (what the source of truth says): sites,
gateways with HA priority, interfaces with recorded MTU, LAN / loopback / tunnel
addresses, tunnels as virtual interfaces described by peer and partition, and
ISP lines. Faults never update NetBox, so a record can be stale.
NetBox must be empty (scripts/netbox-up.sh reset).
"""
import sys
import time

from ..sim.estate import _h
from ..sim.hybrid import HybridRun
from .client import NetBox


def slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


def backbone(run_dir):
    """Carrier backbone in the structure of the research network's NetBox: roles
    Backbone and CPE, customers as tenants, circuits for core and access lines,
    cables between router interfaces (an interlink through customer switches is
    recorded as one cable between the two routers), recorded MTUs. Customer hosts
    and switches are not the operator's equipment and are not recorded."""
    import json
    t0 = time.time()
    topo = json.load(open(f"{run_dir}/ground_truth.json"))["topology"]
    nb = NetBox()
    if nb.count("/api/dcim/devices/"):
        sys.exit("NetBox already has devices; run scripts/netbox-up.sh reset first")
    nodes = topo["nodes"]
    juniper = nb.post("/api/dcim/manufacturers/", {"name": "Juniper", "slug": "juniper"})["id"]
    dts = {"backbone": nb.post("/api/dcim/device-types/", {"manufacturer": juniper, "model": "MX480", "slug": "mx480"})["id"],
           "cpe": nb.post("/api/dcim/device-types/", {"manufacturer": juniper, "model": "SRX300", "slug": "srx300"})["id"]}
    roles = {"backbone": nb.post("/api/dcim/device-roles/", {"name": "Backbone", "slug": "backbone", "color": "2196f3"})["id"],
             "cpe": nb.post("/api/dcim/device-roles/", {"name": "CPE", "slug": "cpe", "color": "4caf50"})["id"]}
    tenants = {c: nb.post("/api/tenancy/tenants/", {"name": c, "slug": slug(c)})["id"] for c in topo.get("customers", {})}
    routers = {k: n for k, n in nodes.items() if n["role"] in ("backbone", "cpe")}
    site_names = sorted({n["site"] for n in routers.values()})
    site_id = {x["name"]: x["id"] for x in nb.bulk("/api/dcim/sites/", [
        {"name": s, "slug": slug(s), "status": "active",
         **({"tenant": tenants[next(n["customer"] for n in routers.values() if n["site"] == s)]}
            if any(n["site"] == s and n.get("customer") for n in routers.values()) else {})} for s in site_names])}
    dev_id = {x["name"]: x["id"] for x in nb.bulk("/api/dcim/devices/", [
        {"name": k, "site": site_id[n["site"]], "device_type": dts[n["role"]], "role": roles[n["role"]],
         "status": "active", **({"tenant": tenants[n["customer"]]} if n.get("customer") else {})}
        for k, n in routers.items()])}

    def far_end(dev, ifn):               # through customer switches to the next router
        seen, i = {dev}, nodes[dev]["interfaces"][ifn]
        while nodes[i["peer"]]["role"] == "switch":
            sw = i["peer"]
            seen.add(sw)
            i = next(v for v in nodes[sw]["interfaces"].values() if v["peer"] not in seen)
        return i["peer"], i["peer_if"]
    ifs, ips = [], []
    for k, n in routers.items():
        ifs.append({"device": dev_id[k], "name": "lo0", "type": "virtual", "description": "router id"})
        ips.append((k, "lo0", f"{n['loopback']}/32"))
        for ifn, i in n["interfaces"].items():
            peer, pif = far_end(k, ifn)
            desc = {"core": f"core to {peer}", "access": f"access line to {peer}",
                    "interlink": f"interlink to {peer}", "client": "client port"}[i["kind"]]
            ifs.append({"device": dev_id[k], "name": ifn, "type": "10gbase-x-sfpp" if i["kind"] != "client" else "1000base-t",
                        "mtu": i.get("mtu", topo.get("mtu", 1500)), "description": desc})
            if i.get("ip"):
                ips.append((k, ifn, i["ip"]))
    if_id = {(x["device"]["name"], x["name"]): x["id"] for x in nb.bulk("/api/dcim/interfaces/", ifs)}
    nb.bulk("/api/ipam/ip-addresses/", [{"address": ip, "status": "active", "assigned_object_type": "dcim.interface",
                                         "assigned_object_id": if_id[(d, i)]} for d, i, ip in ips])
    # cables: router interface to router interface
    done, cables = set(), []
    for k, n in routers.items():
        for ifn, i in n["interfaces"].items():
            if i["kind"] == "client":
                continue
            peer, pif = far_end(k, ifn)
            key = tuple(sorted([(k, ifn), (peer, pif)]))
            if peer in routers and key not in done:
                done.add(key)
                cables.append({"a_terminations": [{"object_type": "dcim.interface", "object_id": if_id[(k, ifn)]}],
                               "b_terminations": [{"object_type": "dcim.interface", "object_id": if_id[(peer, pif)]}],
                               "status": "connected", "label": i["kind"]})
    nb.bulk("/api/dcim/cables/", cables)
    # circuits for core and access lines
    prov = {}
    ctype = {x: nb.post("/api/circuits/circuit-types/", {"name": x, "slug": slug(x)})["id"] for x in ("Core line", "Access line")}
    circuits = []
    for l in topo["links"]:
        if l.get("circuit"):
            p = l.get("provider", "Carrier-A")
            if p not in prov:
                prov[p] = nb.post("/api/circuits/providers/", {"name": p, "slug": slug(p)})["id"]
            cust = nodes[l["a"]].get("customer") or nodes[l["b"]].get("customer")
            circuits.append({"cid": l["circuit"], "provider": prov[p], "status": "active",
                             "type": ctype["Core line" if l["kind"] == "core" else "Access line"],
                             "description": f"{l['a']}:{l['a_if']} <-> {l['b']}:{l['b_if']}",
                             **({"tenant": tenants[cust]} if cust else {})})
    nb.bulk("/api/circuits/circuits/", circuits)
    pf = [{"prefix": n["lan"], "status": "active", "tenant": tenants[n["customer"]], "description": f"LAN behind {k}",
           "scope_type": "dcim.site", "scope_id": site_id[n["site"]]} for k, n in routers.items() if n.get("lan")]
    nb.bulk("/api/ipam/prefixes/", pf)
    print(f"NetBox populated in {time.time() - t0:.0f} s: {len(site_names)} sites, {len(routers)} devices, "
          f"{len(ifs)} interfaces, {len(ips)} addresses, {len(cables)} cables, {len(circuits)} circuits, {len(pf)} prefixes")


def main():
    run_dir = sys.argv[1]
    import json as _json
    if _json.load(open(f"{run_dir}/ground_truth.json"))["topology"].get("kind") == "backbone":
        return backbone(run_dir)
    est = sys.argv[sys.argv.index("--estate") + 1] if "--estate" in sys.argv else "250"
    t0 = time.time()
    r = HybridRun(run_dir, profile=["prod", f"estate:{est}"])
    nb = NetBox()
    if nb.count("/api/dcim/devices/"):
        sys.exit("NetBox already has devices; run scripts/netbox-up.sh reset first")
    topo, e = r.topo, r.estate
    for cf in ({"name": "cluster_prio", "label": "HA cluster priority", "type": "integer", "object_types": ["dcim.device"]},
               {"name": "tunnel_id", "label": "Tunnel ID", "type": "text", "object_types": ["dcim.interface"]},
               {"name": "remote_host", "label": "Tunnel remote host", "type": "text", "object_types": ["dcim.interface"]},
               {"name": "partition", "label": "VPN partition", "type": "text", "object_types": ["dcim.interface"]},
               {"name": "ospf_cost", "label": "OSPF cost", "type": "integer", "object_types": ["dcim.interface"]},
               {"name": "isp_line", "label": "ISP line", "type": "text", "object_types": ["dcim.interface"]}):
        nb.post("/api/extras/custom-fields/", cf)
    mf = nb.post("/api/dcim/manufacturers/", {"name": "Provider", "slug": "provider"})["id"]
    dt = nb.post("/api/dcim/device-types/", {"manufacturer": mf, "model": "security-gateway", "slug": "security-gateway"})["id"]
    ht = nb.post("/api/dcim/device-types/", {"manufacturer": mf, "model": "lan-host", "slug": "lan-host"})["id"]
    role_gw = nb.post("/api/dcim/device-roles/", {"name": "Security gateway", "slug": "sg", "color": "2196f3"})["id"]
    role_h = nb.post("/api/dcim/device-roles/", {"name": "LAN host", "slug": "host", "color": "9e9e9e"})["id"]
    regions = {}
    for name in sorted({"core"} | {s["region"] for s in e.sites.values()}):
        regions[name] = nb.post("/api/dcim/regions/", {"name": name, "slug": slug(name)})["id"]

    # sites
    sites = []
    for name, s in topo.get("sites", {}).items():
        sites.append({"name": name, "slug": slug(name), "region": regions["core"], "status": "active",
                      "description": "hub" if s.get("hub") else "", "comments": f"LAN {s['lan']}"})
    for name, s in e.sites.items():
        sites.append({"name": name, "slug": slug(name), "region": regions[s["region"]], "status": "active",
                      "description": "hub" if s["hub"] else "", "comments": f"LAN {s['lan']}"})
    site_id = {x["name"]: x["id"] for x in nb.bulk("/api/dcim/sites/", sites)}

    # devices
    devs = []
    for name, n in topo["nodes"].items():
        if n["role"] == "isp":
            continue
        gw = n["role"] == "gateway"
        devs.append({"name": name, "site": site_id[n["site"]], "device_type": dt if gw else ht,
                     "role": role_gw if gw else role_h, "status": "active",
                     "custom_fields": {"cluster_prio": n.get("cluster_prio")}})
    for name, d in e.devices.items():
        devs.append({"name": name, "site": site_id[d["site"]], "device_type": dt, "role": role_gw,
                     "status": "active", "custom_fields": {"cluster_prio": d["inst"] if d["is_ha"] else None}})
    dev_id = {x["name"]: x["id"] for x in nb.bulk("/api/dcim/devices/", devs)}

    # interfaces (recorded MTU) and their addresses
    ifs, ips = [], []

    def iface(dev, name, kind, mtu, desc="", cf=None, ip=None):
        ifs.append({"device": dev_id[dev], "name": name, "type": "virtual" if kind == "tunnel" else "1000base-t",
                    "mtu": mtu, "description": desc, "custom_fields": cf or {}})
        if ip:
            ips.append((dev, name, ip))
    for name, n in topo["nodes"].items():
        if n["role"] == "isp":
            continue
        if n.get("loopback"):
            iface(name, "lo", "tunnel", 65536, "router id", ip=f"{n['loopback']}/32")
        for ifn, i in n["interfaces"].items():
            peer = "ISP" if topo["nodes"][i["peer"]]["role"] == "isp" else i["peer"]
            if i["kind"] == "tunnel":
                iface(name, ifn, "tunnel", 1476, f"{i['tunnel_id']} to {peer} ({i['partition']})",
                      {"tunnel_id": i["tunnel_id"], "remote_host": peer, "partition": i["partition"],
                       "ospf_cost": i["cost"], "isp_line": i.get("line_id")}, i.get("ip"))
            else:
                iface(name, ifn, i["kind"], topo.get("mtu", 1500),
                      "LAN" if i["kind"] == "lan" else f"WAN to {peer}" if i["kind"] == "wan" else f"to {peer}",
                      {"isp_line": i.get("line_id")}, i.get("ip"))
        if n["role"] == "host":
            iface(name, "br0", "lan", 1500, "LAN bridge", ip=f"{n['ip']}/24")
    for name, d in e.devices.items():
        iface(name, "lo", "tunnel", 65536, "router id", ip=f"{d['router_id']}/32")
        iface(name, "eth1", "lan", 1500, "LAN", ip=d["lan"].replace(".0/24", f".{d['inst'] + 1}/24"))
        for ln in range(1, d["lines"] + 1):
            iface(name, f"eth{ln + 1}", "wan", 1500, "WAN to ISP", {"isp_line": f"LINE-{_h(name, ln) % 9000 + 1000}"})
        for t in e.tunnels[name]:
            iface(name, t["iface"], "tunnel", 1476, f"{t['tunnel']} to {t['remote_host']} ({t['partition']})",
                  {"tunnel_id": t["tunnel"], "remote_host": t["remote_host"], "partition": t["partition"],
                   "ospf_cost": 100 if "primary" in t["partition"] else 150 if "mesh" in t["partition"] else 200})
    created = nb.bulk("/api/dcim/interfaces/", ifs, chunk=1000)
    if_id = {(x["device"]["name"], x["name"]): x["id"] for x in created}
    nb.bulk("/api/ipam/ip-addresses/", [{"address": ip, "status": "active", "assigned_object_type": "dcim.interface",
                                         "assigned_object_id": if_id[(dev, ifn)]} for dev, ifn, ip in ips], chunk=1000)
    # LAN prefixes
    pf = [{"prefix": s["lan"], "site": site_id[n], "status": "active", "description": f"LAN {n}"}
          for n, s in list(topo.get("sites", {}).items()) + list(e.sites.items())]
    try:
        nb.bulk("/api/ipam/prefixes/", pf)
    except RuntimeError:      # newer NetBox scopes prefixes differently
        nb.bulk("/api/ipam/prefixes/", [{"prefix": p["prefix"], "scope_type": "dcim.site", "scope_id": p["site"],
                                         "status": "active", "description": p["description"]} for p in pf])
    print(f"NetBox populated in {time.time() - t0:.0f} s: {len(sites)} sites, {len(devs)} devices, "
          f"{len(ifs)} interfaces, {len(ips)} addresses, {len(pf)} prefixes")


if __name__ == "__main__":
    main()
