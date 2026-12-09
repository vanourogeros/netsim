"""Topology dispatch and lab writer.

A builder (clos.py, sdwan.py) turns a scenario into a topology dict, which is
stored verbatim in ground_truth.json:

  nodes: {name: {role, mgmt_ip, interfaces: {ifname: {ip, peer, peer_if, kind, ...}}, ...}}
  links: [{a, a_if, b, b_if, kind, subnet}]          (containerlab veth links)

and per-node files (FRR config, boot script, HA config), which are written
under runs/<id>/lab/config/<node>/ and bind-mounted into the container.
Interfaces of kind "tunnel" exist only inside a node; every other kind is a
veth link.
"""
import importlib
import ipaddress
import json
import os

IMAGE = "netsim-node:frr10.5.0"
SYSLOG_PORT = 5514
NETFLOW_PORT = 2055
MTU = 1500          # containerlab defaults to 9500; use a normal Ethernet MTU


class Builder:
    """Shared bookkeeping for topology builders."""

    def __init__(self, sc, lab="netsim"):
        self.sc = sc
        self.mgmt = ipaddress.ip_network(sc["mgmt_subnet"])
        self.nodes, self.links = {}, []
        self.lab = lab

    def node(self, name, role, **kw):
        self.nodes[name] = {"role": role, "mgmt_ip": str(self.mgmt[10 + len(self.nodes) + 1]),
                            "interfaces": {}, **kw}
        return self.nodes[name]

    def link(self, a, a_if, a_ip, b, b_if, b_ip, kind, a_mtu=None, b_mtu=None, **extra):
        self.nodes[a]["interfaces"][a_if] = {"ip": a_ip, "peer": b, "peer_if": b_if, "kind": kind}
        self.nodes[b]["interfaces"][b_if] = {"ip": b_ip, "peer": a, "peer_if": a_if, "kind": kind}
        if a_mtu:
            self.nodes[a]["interfaces"][a_if]["mtu"] = a_mtu
        if b_mtu:
            self.nodes[b]["interfaces"][b_if]["mtu"] = b_mtu
        if a_mtu or b_mtu:
            extra["mtu"] = max(a_mtu or MTU, b_mtu or MTU)
        ip = a_ip or b_ip
        self.links.append({"a": a, "a_if": a_if, "b": b, "b_if": b_if, "kind": kind,
                           "subnet": str(ipaddress.ip_interface(ip).network) if ip else None, **extra})

    def next_if(self, name):
        used = [int(i[3:]) for i in self.nodes[name]["interfaces"] if i.startswith("eth")]
        return f"eth{max(used, default=0) + 1}"

    def topo(self, **extra):
        return {"lab": self.lab, "kind": self.sc.get("kind", "clos"),
                "mgmt": {"network": f"{self.lab}-mgmt", "subnet": str(self.mgmt),
                         "gateway": str(self.mgmt[1])},
                "mtu": MTU, "nodes": self.nodes, "links": self.links, **extra}


def builder_module(kind):
    if kind not in ("clos", "sdwan", "backbone"):
        raise ValueError(f"unknown topology kind {kind!r}")
    return importlib.import_module(f"netsim.emu.{kind}")


def build(sc):
    return builder_module(sc.get("kind", "clos")).build(sc)


def link_ifs(n):
    return [i for i, x in n["interfaces"].items() if x["kind"] != "tunnel"]


def boot_script(name, n, topo, sc, extra):
    """Idempotent node setup, run once links exist and again after power-on."""
    link = sc["link"]
    netem = f"rate {link['rate_mbit']}mbit limit {link['queue_pkts']}"
    if link.get("delay_ms"):
        netem = f"delay {link['delay_ms']}ms " + netem
    ifs = link_ifs(n)
    lines = ["#!/bin/sh", f"# boot script for {name} (generated)", "mkdir -p /run/gwos",
             f"for i in {' '.join(ifs)}; do",
             "  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done",
             # no segmentation offload: counters and flow samples see real packets
             "  ethtool -K $i tso off gso off gro off >/dev/null 2>&1",
             f"  tc qdisc replace dev $i root netem {netem}",
             "done"]
    lines += [f"ip link set dev {i} mtu {n['interfaces'][i].get('mtu', MTU)}" for i in ifs]
    lines += extra
    if n.get("exports_flows"):
        f = sc["flows"]
        tmo = " ".join(f"-t {k}={v}" for k, v in (
            ("maxlife", f["active_timeout_s"]), ("expint", 5), ("tcp", f["idle_timeout_s"]),
            ("udp", f["idle_timeout_s"]), ("icmp", f["idle_timeout_s"]),
            ("general", f["idle_timeout_s"]), ("tcp.fin", 5), ("tcp.rst", 5)))
        dest = f"{topo['mgmt']['gateway']}:{NETFLOW_PORT}"
        # one softflowd per interface, ingress only: a flow is reported once per hop
        lines += ["pkill -x softflowd; sleep 0.2"]
        lines += [f"softflowd -i {i[3:]}:{i} -n {dest} -v 5 -s {f['sampling']} {tmo} "
                  f"-p /run/softflowd.{i}.pid -c /run/softflowd.{i}.ctl inbound" for i in ifs]
    lines.append("true")
    return "\n".join(lines) + "\n"


def write_lab(topo, sc, lab_dir):
    """Write node files and the containerlab topology; return its path."""
    files = builder_module(topo["kind"]).files(topo, sc)
    cnodes = {}
    target = f"{topo['mgmt']['gateway']}:{SYSLOG_PORT}"
    for name, n in topo["nodes"].items():
        nf = files.get(name, {})
        boot = nf.pop("boot", [])
        # routes go into their own script: re-run when an interface comes back up
        # (the kernel drops routes through a link that goes down)
        rl = [i for i, l in enumerate(boot) if l.startswith(("ip route ", "ip rule "))]
        if rl:
            nf["netsim/routes.sh"] = "#!/bin/sh\n" + "\n".join(boot[i] for i in rl) + "\ntrue\n"
            boot = [l for i, l in enumerate(boot) if i not in rl[:-1]]
            boot[boot.index(next(l for l in boot if l.startswith(("ip route ", "ip rule "))))] = \
                "sh /etc/gwos/routes.sh"
        nf["netsim/boot.sh"] = boot_script(name, n, topo, sc, boot)
        d = os.path.abspath(os.path.join(lab_dir, "config", name))
        for rel, text in nf.items():
            p = os.path.join(d, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write(text)
        c = {"mgmt-ipv4": n["mgmt_ip"], "env": {"NODE_ROLE": n["role"], "SYSLOG_TARGET": target},
             "binds": [f"{d}/netsim:/etc/gwos"]}
        if any(k.startswith("frr/") for k in nf):
            c["binds"].append(f"{d}/frr:/etc/frr")
        cnodes[name] = c
    clab = {
        "name": topo["lab"],
        "mgmt": {"network": topo["mgmt"]["network"], "ipv4-subnet": topo["mgmt"]["subnet"]},
        "topology": {
            "defaults": {"kind": "linux", "image": IMAGE},
            "nodes": cnodes,
            "links": [{"endpoints": [f"{l['a']}:{l['a_if']}", f"{l['b']}:{l['b_if']}"], "mtu": l.get("mtu", MTU)}
                      for l in topo["links"]],
        },
    }
    path = os.path.join(lab_dir, f"{topo['lab']}.clab.yml")
    with open(path, "w") as f:
        json.dump(clab, f, indent=1)   # JSON is valid YAML
    return path
