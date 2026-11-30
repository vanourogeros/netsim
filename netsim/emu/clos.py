"""Clos fabric: eBGP leaf-spine with ECMP.

Addressing (deterministic, so the simulator can rebuild it from the scenario):
  spine s loopback   10.255.0.s/32      ASN 65000
  leaf  l loopback   10.255.1.l/32      ASN 65100+l
  spine s -- leaf l  10.1.s.2(l-1)/31   (spine even, leaf odd)
  host  k subnet     10.20.k.0/24       (leaf .1, host .2), k global 1-based
Interfaces: spine ethL -> leaf L; leaf ethS -> spine S, then host ports.
"""
import ipaddress

from .topo import Builder

SPINE_ASN = 65000

DAEMONS = """bgpd=yes
vtysh_enable=yes
zebra_options="  -A 127.0.0.1 -s 90000000"
mgmtd_options="  -A 127.0.0.1"
bgpd_options="   -A 127.0.0.1"
staticd_options="-A 127.0.0.1"
"""


def build(sc):
    S, L, H = sc["spines"], sc["leaves"], sc["hosts_per_leaf"]
    b = Builder(sc)
    for s in range(1, S + 1):
        b.node(f"spine{s}", "spine", asn=SPINE_ASN, loopback=f"10.255.0.{s}", exports_flows=True)
    for l in range(1, L + 1):
        b.node(f"leaf{l}", "leaf", asn=65100 + l, loopback=f"10.255.1.{l}", exports_flows=True)
    for s in range(1, S + 1):
        for l in range(1, L + 1):
            b.link(f"spine{s}", f"eth{l}", f"10.1.{s}.{2 * (l - 1)}/31",
                   f"leaf{l}", f"eth{s}", f"10.1.{s}.{2 * (l - 1) + 1}/31", "fabric")
    k = 0
    for l in range(1, L + 1):
        for h in range(1, H + 1):
            k += 1
            b.node(f"host{k}", "host", ip=f"10.20.{k}.2", gateway=f"10.20.{k}.1", site=f"leaf{l}")
            b.link(f"leaf{l}", f"eth{S + h}", f"10.20.{k}.1/24",
                   f"host{k}", "eth1", f"10.20.{k}.2/24", "access")
    return b.topo()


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


def files(topo, sc):
    out = {}
    for name, n in topo["nodes"].items():
        if n["role"] == "host":
            out[name] = {"boot": [f"ip addr replace {n['interfaces']['eth1']['ip']} dev eth1",
                                  f"ip route replace 10.0.0.0/8 via {n['gateway']}"]}
        else:
            out[name] = {
                "frr/frr.conf": frr_conf(name, n, topo), "frr/daemons": DAEMONS,
                "frr/vtysh.conf": "service integrated-vtysh-config\n",
                "boot": ["sysctl -qw net.ipv4.ip_forward=1 net.ipv4.fib_multipath_hash_policy=1 "
                         "net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0",
                         f"sysctl -qw net.ipv4.fib_multipath_hash_seed={n.get('ecmp_hash_seed', 0)} || true"]}
    return out
