"""Clos topology: addressing plan, FRR configs, containerlab topology file.

Addressing (deterministic, so the simulator can rebuild it from the scenario):
  spine s loopback   10.255.0.s/32      ASN 65000
  leaf  l loopback   10.255.1.l/32      ASN 65100+l
  spine s -- leaf l  10.1.s.2(l-1)/31   (spine even, leaf odd)
  host  k subnet     10.20.k.0/24       (leaf .1, host .2), k global 1-based
Interfaces: spine ethL -> leaf L; leaf ethS -> spine S, then host ports.
"""
import ipaddress
import json
import os

IMAGE = "netsim-node:frr10.5.0"
SPINE_ASN = 65000
SYSLOG_PORT = 5514
NETFLOW_PORT = 2055
MTU = 1500          # containerlab defaults to 9500; use a normal Ethernet MTU

DAEMONS = """bgpd=yes
vtysh_enable=yes
zebra_options="  -A 127.0.0.1 -s 90000000"
mgmtd_options="  -A 127.0.0.1"
bgpd_options="   -A 127.0.0.1"
staticd_options="-A 127.0.0.1"
"""


def build(sc):
    S, L, H = sc["spines"], sc["leaves"], sc["hosts_per_leaf"]
    mgmt = ipaddress.ip_network(sc["mgmt_subnet"])
    gw = str(mgmt[1])
    nodes, links = {}, []

    def node(name, role, **kw):
        nodes[name] = {"role": role, "mgmt_ip": str(mgmt[10 + len(nodes) + 1]),
                       "interfaces": {}, **kw}

    def link(a, a_if, a_ip, b, b_if, b_ip, kind):
        nodes[a]["interfaces"][a_if] = {"ip": a_ip, "peer": b, "peer_if": b_if, "kind": kind}
        nodes[b]["interfaces"][b_if] = {"ip": b_ip, "peer": a, "peer_if": a_if, "kind": kind}
        links.append({"a": a, "a_if": a_if, "b": b, "b_if": b_if, "kind": kind,
                      "subnet": str(ipaddress.ip_interface(a_ip).network)})

    for s in range(1, S + 1):
        node(f"spine{s}", "spine", asn=SPINE_ASN, loopback=f"10.255.0.{s}")
    for l in range(1, L + 1):
        node(f"leaf{l}", "leaf", asn=65100 + l, loopback=f"10.255.1.{l}")
    for s in range(1, S + 1):
        for l in range(1, L + 1):
            link(f"spine{s}", f"eth{l}", f"10.1.{s}.{2 * (l - 1)}/31",
                 f"leaf{l}", f"eth{s}", f"10.1.{s}.{2 * (l - 1) + 1}/31", "fabric")
    k = 0
    for l in range(1, L + 1):
        for h in range(1, H + 1):
            k += 1
            node(f"host{k}", "host", ip=f"10.20.{k}.2", gateway=f"10.20.{k}.1", leaf=f"leaf{l}")
            link(f"leaf{l}", f"eth{S + h}", f"10.20.{k}.1/24",
                 f"host{k}", "eth1", f"10.20.{k}.2/24", "access")
    return {"lab": "netsim", "mgmt": {"network": "netsim-mgmt", "subnet": str(mgmt), "gateway": gw},
            "mtu": MTU, "nodes": nodes, "links": links}


def frr_conf(name, n, topo):
    out = ["frr defaults datacenter", f"hostname {name}", "log syslog informational",
           "service integrated-vtysh-config", "!",
           "interface lo", f" ip address {n['loopback']}/32", "!"]
    nets = [f"{n['loopback']}/32"]
    nbrs = []
    for ifn, i in n["interfaces"].items():
        out += [f"interface {ifn}", f" description {i['peer']}:{i['peer_if']}",
                f" ip address {i['ip']}", "!"]
        if i["kind"] == "fabric":
            peer = topo["nodes"][i["peer"]]
            peer_ip = peer["interfaces"][i["peer_if"]]["ip"].split("/")[0]
            nbrs.append((peer_ip, peer["asn"], i["peer"]))
        else:
            nets.append(str(ipaddress.ip_interface(i["ip"]).network))
    out += [f"router bgp {n['asn']}", f" bgp router-id {n['loopback']}",
            " no bgp ebgp-requires-policy", " bgp bestpath as-path multipath-relax",
            " bgp log-neighbor-changes", " timers bgp 3 9"]
    for ip, asn, peer in nbrs:
        out += [f" neighbor {ip} remote-as {asn}", f" neighbor {ip} description {peer}"]
    out += [" address-family ipv4 unicast"] + [f"  network {p}" for p in nets]
    out += ["  maximum-paths 16", " exit-address-family", "!"]
    return "\n".join(out) + "\n"


def write_lab(topo, lab_dir):
    """Write FRR configs and the containerlab topology; return its path."""
    cnodes = {}
    target = f"{topo['mgmt']['gateway']}:{SYSLOG_PORT}"
    for name, n in topo["nodes"].items():
        c = {"mgmt-ipv4": n["mgmt_ip"], "env": {"NODE_ROLE": n["role"]}}
        if n["role"] != "host":
            d = os.path.join(lab_dir, "config", name)
            os.makedirs(d, exist_ok=True)
            for fn, text in (("frr.conf", frr_conf(name, n, topo)), ("daemons", DAEMONS),
                             ("vtysh.conf", "service integrated-vtysh-config\n")):
                with open(os.path.join(d, fn), "w") as f:
                    f.write(text)
            c["binds"] = [f"{os.path.abspath(d)}:/etc/frr"]
            c["env"]["SYSLOG_TARGET"] = target
        cnodes[name] = c
    clab = {
        "name": topo["lab"],
        "mgmt": {"network": topo["mgmt"]["network"], "ipv4-subnet": topo["mgmt"]["subnet"]},
        "topology": {
            "defaults": {"kind": "linux", "image": IMAGE},
            "nodes": cnodes,
            "links": [{"endpoints": [f"{l['a']}:{l['a_if']}", f"{l['b']}:{l['b_if']}"], "mtu": MTU}
                      for l in topo["links"]],
        },
    }
    path = os.path.join(lab_dir, "netsim.clab.yml")
    with open(path, "w") as f:
        json.dump(clab, f, indent=1)   # JSON is valid YAML
    return path
