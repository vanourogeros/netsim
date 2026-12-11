"""Recorded inventory around an emulated backbone: the devices that exist only as
records (NetBox) and, for some, as monitored hosts (Zabbix-shaped view).

Sized after the research backbone's inventory (data/belnet overview): besides
the emulated backbone routers and customer routers there are a few hundred more
managed CPEs, third-party CPEs (no CLI, no monitoring match), optical nodes,
exchange (IX) devices, patch panels and other infrastructure, and several
thousand interfaces. Everything is drawn from the run seed, so NetBox and the
monitoring view agree with each other and across sessions.

Core links are recorded the way the real inventory does it: a backbone router
port is cabled to an optical node port at its site, and the two optical nodes
are cabled to each other; a circuit names the line. Router-to-router cables
exist only for links inside a site and for customer access lines.
"""
import random

TARGET = {"cpe": 278, "third_party": 253, "ix": 11, "patch_panel": 178, "other": 108}


def build(topo, seed):
    """Return the filler inventory for a backbone topology."""
    rng = random.Random(f"inventory-{seed}")
    nodes = topo["nodes"]
    bb = sorted(n for n, v in nodes.items() if v["role"] == "backbone")
    sites = sorted({nodes[b]["site"] for b in bb})
    weights = {b: rng.choice((1, 1, 1, 2, 3, 12, 25)) for b in bb}      # a few routers carry most CPEs
    inv = {"devices": [], "interfaces": [], "cables": [], "circuits": [], "sites": [], "tenants": [],
           "optical": {}, "zabbix_hosts": []}

    def dev(name, role, site, model, tenant=None, status="active"):
        inv["devices"].append({"name": name, "role": role, "site": site, "model": model, "tenant": tenant,
                               "status": status})

    def iface(device, name, typ, mtu=None, desc="", lag=None, ip=None):
        inv["interfaces"].append({"device": device, "name": name, "type": typ, "mtu": mtu, "description": desc,
                                  "lag": lag, "ip": ip})
    # optical nodes: one per backbone site, a second at larger sites
    for s in sites:
        n_here = sum(1 for b in bb if nodes[b]["site"] == s)
        names = [f"oadm{sites.index(s) + 1:02d}-a"] + ([f"oadm{sites.index(s) + 1:02d}-b"] if n_here > 1 else [])
        inv["optical"][s] = names
        for nm in names:
            dev(nm, "Optical", s, "6500")
    # core links: router port - optical port ... optical port - router port
    port = {}
    def oport(node):
        port[node] = port.get(node, 0) + 1
        return f"{(port[node] - 1) // 8 + 1}-{(port[node] - 1) % 8 + 1}"
    for l in topo["links"]:
        if l["kind"] != "core":
            continue
        a, z = l["a"], l["b"]
        sa, sz = nodes[a]["site"], nodes[z]["site"]
        if sa == sz:
            inv["cables"].append(((a, l["a_if"]), (z, l["b_if"]), "core"))
            continue
        oa, oz = rng.choice(inv["optical"][sa]), rng.choice(inv["optical"][sz])
        pa, pz, la, lz = oport(oa), oport(oz), oport(oa), oport(oz)
        iface(oa, f"client-{pa}", "10gbase-x-sfpp", desc=f"client port to {a}")
        iface(oz, f"client-{pz}", "10gbase-x-sfpp", desc=f"client port to {z}")
        iface(oa, f"line-{la}", "other", desc=f"line to {oz}")
        iface(oz, f"line-{lz}", "other", desc=f"line to {oa}")
        inv["cables"] += [((a, l["a_if"]), (oa, f"client-{pa}"), "core"), ((z, l["b_if"]), (oz, f"client-{pz}"), "core"),
                          ((oa, f"line-{la}"), (oz, f"line-{lz}"), "optical")]
        l["optical"] = {"a_node": oa, "a_client": f"client-{pa}", "a_line": f"line-{la}",
                        "z_node": oz, "z_client": f"client-{pz}", "z_line": f"line-{lz}"}
    # more ports on backbone routers: LAGs with members and logical units (median about 59 interfaces)
    nxt = {b: 100 for b in bb}
    for b in bb:
        for k in range(rng.choice((2, 3, 3, 4, 6, 10))):
            iface(b, f"ae{k}", "lag", 9100, f"aggregate {k}")
            for _ in range(rng.choice((2, 2, 4))):
                nxt[b] += 1
                iface(b, f"eth{nxt[b]}", "10gbase-x-sfpp", 9100, f"member of ae{k}", lag=f"ae{k}")
            for u in range(rng.choice((1, 2, 4, 8))):
                iface(b, f"ae{k}.{100 + u}", "virtual", 9000, f"unit {100 + u}")
    # managed CPEs that are not emulated
    have_cpe = sum(1 for v in nodes.values() if v["role"] == "cpe")
    k, cust = have_cpe, 0
    while k < TARGET["cpe"]:
        cust += 1
        tenant = f"org{cust:03d}"
        inv["tenants"].append(tenant)
        for s in range(rng.choice((1, 1, 1, 2, 3))):
            if k >= TARGET["cpe"]:
                break
            k += 1
            site = f"{tenant}-s{s + 1}"
            inv["sites"].append((site, tenant))
            name = f"ce{k:03d}.{tenant}"
            status = "active" if rng.random() < 0.97 else rng.choice(("staged", "decommissioning"))
            dev(name, "CPE", site, rng.choice(("SRX300",) * 6 + ("SRX345", "MX204", "EX2300")), tenant, status)
            pe = rng.choices(bb, weights=[weights[b] for b in bb])[0]
            nxt[pe] += 1
            # addresses follow the record number, so both ends and every tool agree on them
            lo = f"10.255.{2 + k // 250}.{k % 250 + 1}"
            pe_ip, ce_ip = f"10.1.{k // 128}.{2 * (k % 128)}", f"10.1.{k // 128}.{2 * (k % 128) + 1}"
            iface(pe, f"eth{nxt[pe]}", "10gbase-x-sfpp", 1600, f"access to {name}", ip=f"{pe_ip}/31")
            iface(name, "eth1", "10gbase-x-sfpp", 1600, f"access to {pe}", ip=f"{ce_ip}/31")
            inv["cables"].append(((pe, f"eth{nxt[pe]}"), (name, "eth1"), "access"))
            inv["circuits"].append({"cid": f"ACC-{k:03d}", "provider": rng.choice(("Carrier-A", "Carrier-B", "Carrier-C")),
                                    "type": "Access line", "tenant": tenant,
                                    "description": f"{name}:eth1 <-> {pe}:eth{nxt[pe]}"})
            iface(name, "lo0", "virtual", None, "router id", ip=f"{lo}/32")
            for p in range(2, rng.choice((4, 6, 6, 8, 12, 23))):
                iface(name, f"eth{p}", "1000base-t", 1500, "client port" if p < 4 else "")
            if status == "active":
                # most monitored hosts match only on the display name; a few use a short or different name
                u = rng.random()
                tech = f"{name}.mgmt.net.example"
                disp = name if u < 0.95 else name.split(".")[0] if u < 0.98 else f"cpe-{k:03d}"
                inv["zabbix_hosts"].append({"host": tech, "name": disp, "netbox": name, "pe": pe,
                                            "pe_if": f"eth{nxt[pe]}", "enabled": rng.random() < 0.98,
                                            "loopback": lo, "ip": ce_ip, "pe_ip": pe_ip, "tenant": tenant})
    # third-party CPEs: recorded, never cabled into our equipment, not monitored under a matching name
    for i in range(TARGET["third_party"]):
        site = f"tp-site-{i + 1:03d}"
        inv["sites"].append((site, None))
        name = f"tp{i + 1:03d}"
        dev(name, "Third-Party CPE", site, rng.choice(("Aruba 2930", "Aruba 2930", "EX2300")))
        for p in range(1, rng.choice((6, 7, 8, 12))):
            iface(name, f"port{p}", "1000base-t", None)
    # exchange equipment
    for i in range(TARGET["ix"]):
        s = sites[i % min(4, len(sites))]
        name = f"ix{i + 1:02d}.{s}"
        dev(name, "IX", s, "MX480")
        for p in range(1, rng.choice((46, 62, 62, 76, 85))):
            iface(name, f"eth{p}", "10gbase-x-sfpp", 9100, "")
    for i in range(TARGET["patch_panel"]):
        dev(f"pp{i + 1:03d}", "Patch panel", rng.choice(sites), "24-port panel")
    for i in range(TARGET["other"]):
        dev(f"infra{i + 1:03d}", "Infrastructure", rng.choice(sites), rng.choice(("PDU", "Console server", "OOB switch")))
    return inv
