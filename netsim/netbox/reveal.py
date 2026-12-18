"""Put the customer switches of a backbone run on record in NetBox, or take them off again.

  python3 -m netsim.netbox.reveal runs/<id> on [--no-mtu] | off

By default equipment that is not the operator's is in no inventory, and a line that runs
through it is recorded as one cable between the operator's routers. `on` records each such
switch (role "Customer switch", port MTU as it really is) and re-cables the line through
them, so the inventory shows the path. This is a difficulty factor for experiments: the same
recorded incident, with or without the path on record.
"""
import json
import sys

from .client import NetBox


def _one(nb, path, **params):
    r = nb.get(path, **params)["results"]
    return r[0] if r else None


def main(run_dir, mode, *flags):
    with_mtu = "--no-mtu" not in flags       # the switches on record, with or without what their ports pass
    nb = NetBox()
    topo = json.load(open(f"{run_dir}/ground_truth.json"))["topology"]
    nodes = topo["nodes"]
    sw = {k: n for k, n in nodes.items() if n["role"] == "switch"}
    iface = lambda dev, ifn: _one(nb, "/api/dcim/interfaces/", device=dev, name=ifn)
    # router ports that face a switch, and the router at the far end of that line
    ends = [(k, ifn, i["peer"], i["peer_if"], i.get("far")) for k, n in nodes.items() if n["role"] != "switch"
            for ifn, i in n["interfaces"].items() if i["peer"] in sw]
    if mode == "on":
        if _one(nb, "/api/dcim/devices/", name=next(iter(sw))):
            return print("already on record")
        role = _one(nb, "/api/dcim/device-roles/", slug="customer-switch") or nb.post(
            "/api/dcim/device-roles/", {"name": "Customer switch", "slug": "customer-switch", "color": "9e9e9e"})
        mf = _one(nb, "/api/dcim/manufacturers/")
        dt = _one(nb, "/api/dcim/device-types/", slug="l2-switch") or nb.post(
            "/api/dcim/device-types/", {"manufacturer": mf["id"], "model": "L2 switch", "slug": "l2-switch"})
        for dev, ifn, _, _, _ in ends:                      # the one-cable shortcut goes
            i = iface(dev, ifn)
            if i.get("cable"):
                nb._req("DELETE", f"/api/dcim/cables/{i['cable']['id']}/")
        for k, n in sorted(sw.items()):
            site = _one(nb, "/api/dcim/sites/", name=n["site"])
            tenant = _one(nb, "/api/tenancy/tenants/", name=n.get("customer", ""))
            d = nb.post("/api/dcim/devices/", {"name": k, "role": role["id"], "device_type": dt["id"], "site": site["id"],
                                               "status": "active", **({"tenant": tenant["id"]} if tenant else {}),
                                               "comments": "Customer-owned; not managed or monitored by us."})
            nb.bulk("/api/dcim/interfaces/", [{"device": d["id"], "name": ifn, "type": "1000base-t",
                                               **({"mtu": n["port_mtu"]} if with_mtu else {}),
                                               "description": f"{i['kind']} to {i['peer']}"}
                                              for ifn, i in sorted(n["interfaces"].items())])
        done = set()
        for k, n in sw.items():
            for ifn, i in n["interfaces"].items():
                key = tuple(sorted([(k, ifn), (i["peer"], i["peer_if"])]))
                if key in done:
                    continue
                done.add(key)
                a, b = iface(*key[0]), iface(*key[1])
                nb.post("/api/dcim/cables/", {"a_terminations": [{"object_type": "dcim.interface", "object_id": a["id"]}],
                                              "b_terminations": [{"object_type": "dcim.interface", "object_id": b["id"]}],
                                              "status": "connected", "label": "interlink"})
        for dev, ifn, peer, _, _ in ends:
            nb._req("PATCH", f"/api/dcim/interfaces/{iface(dev, ifn)['id']}/",
                    {"description": f"interlink to {peer} (customer switch)"})
        print(f"on record: {len(sw)} customer switches, {len(done)} cables")
    else:
        for k in sw:
            d = _one(nb, "/api/dcim/devices/", name=k)
            if d:
                nb._req("DELETE", f"/api/dcim/devices/{d['id']}/")
        for dev, ifn, _, _, _ in ends:                      # deleting a device leaves its cables on our ports
            i = iface(dev, ifn)
            if i.get("cable") and not any(p["device"]["name"] in nodes and nodes[p["device"]["name"]]["role"] != "switch"
                                          for p in (i.get("link_peers") or [])):
                nb._req("DELETE", f"/api/dcim/cables/{i['cable']['id']}/")
        seen = set()
        for dev, ifn, _, _, far in ends:
            me = iface(dev, ifn)
            nb._req("PATCH", f"/api/dcim/interfaces/{me['id']}/", {"description": f"interlink to {far}"})
            other = next((d, f) for d, f, _, _, fr in ends if d == far and fr == dev)
            key = tuple(sorted([(dev, ifn), other]))
            if key in seen or iface(dev, ifn).get("cable"):
                continue
            seen.add(key)
            nb.post("/api/dcim/cables/", {"a_terminations": [{"object_type": "dcim.interface", "object_id": me["id"]}],
                                          "b_terminations": [{"object_type": "dcim.interface", "object_id": iface(*other)["id"]}],
                                          "status": "connected", "label": "interlink"})
        print(f"off record: {len(sw)} customer switches removed, {len(seen)} direct cables restored")


if __name__ == "__main__":
    main(*sys.argv[1:])
