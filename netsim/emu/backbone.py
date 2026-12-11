"""Carrier backbone: IS-IS level 2 partial mesh, LDP label switching, iBGP with
route reflectors, and managed customer routers (CPE) attached to it.

Modelled on the research backbone in data/belnet (44 routers at 27 sites; most
routers have two IS-IS neighbours, a few are hubs). The core is BGP-free in the
forwarding sense: customer prefixes are BGP routes whose next hop is a loopback
reached over an LDP label-switched path, so customer traffic is MPLS-labelled
inside the provider network, including on a CPE-to-CPE interlink.

Scenario:
  "backbone": {"routers": 6, "chords": 1, "reflectors": 2}
  "customers": [{"name": "custa", "sites": [
       {"cpes": 2, "attach": ["bb03", "bb04"], "interlink": {"switches": 2, "switch_mtu": 1500}},
       {"cpes": 1, "attach": ["bb06"]}]}, ...]

Addressing:
  backbone router n   loopback 10.255.0.n     CPE k   loopback 10.255.1.k
  link m              10.0.(m // 128).2(m % 128)/31
  customer site j     LAN 172.20.j.0/24 (first CPE .1, host .10); a second CPE at the
                      site serves the alternate LAN 172.21.j.0/24 (CPE .1, host .10)
MTU: core links 9100, CPE uplinks and interlinks 1600 on the routers; customer
switches on an interlink forward at their own MTU (default 1500).
"""
import random

from .topo import Builder

DAEMONS = """isisd=yes
ldpd=yes
bgpd=yes
vtysh_enable=yes
zebra_options="  -A 127.0.0.1 -s 90000000"
mgmtd_options="  -A 127.0.0.1"
isisd_options="  -A 127.0.0.1"
ldpd_options="   -A 127.0.0.1"
bgpd_options="   -A 127.0.0.1"
staticd_options="-A 127.0.0.1"
"""
ASN = 65000
CORE_MTU, EDGE_MTU = 9100, 1600


def build(sc):
    b = Builder(sc)
    bb = sc["backbone"]
    n = bb["routers"]
    rng = random.Random(f"backbone-{bb.get('seed', 1)}")   # not the scenario name: variants keep the same wiring
    names = [f"bb{i:02d}" for i in range(1, n + 1)]
    sizes = bb.get("site_sizes") or [2] * ((n + 1) // 2)
    site_of = [f"pop{k + 1:02d}" for k, sz in enumerate(sizes) for _ in range(sz)][:n]
    site_of += [f"pop{len(sizes) + 1:02d}"] * (n - len(site_of))
    for i, name in enumerate(names, 1):
        b.node(name, "backbone", loopback=f"10.255.0.{i}", index=i, site=site_of[i - 1],
               reflector=i <= bb.get("reflectors", 2), exports_flows=True)
    state = {"m": 0}

    def p2p(a, z, kind, metric, a_mtu, z_mtu, **extra):
        state["m"] += 1
        m = state["m"]
        base = f"10.0.{m // 128}.{2 * (m % 128)}"
        ip_a, ip_z = base + "/31", f"10.0.{m // 128}.{2 * (m % 128) + 1}/31"
        ia, iz = b.next_if(a), b.next_if(z)
        b.link(a, ia, ip_a, z, iz, ip_z, kind, a_mtu=a_mtu, b_mtu=z_mtu, **extra)
        for node, ifn in ((a, ia), (z, iz)):
            b.nodes[node]["interfaces"][ifn].update(metric=metric, isis=True)
        return ia, iz
    for i in range(n):                                   # ring: most routers have two neighbours
        p2p(names[i], names[(i + 1) % n], "core", 100, CORE_MTU, CORE_MTU, circuit=f"CORE-{i + 1:03d}")
    seen = {(i, (i + 1) % n) for i in range(n)}
    hubs = rng.sample(range(n), bb["hubs"]) if bb.get("hubs") else None
    want, tries = n + bb.get("chords", 1), 0
    while len(seen) < want and tries < 50 * want:        # chords, concentrated on a few hub routers
        tries += 1
        i = rng.choice(hubs) if hubs else rng.randrange(n)
        j = rng.randrange(n)
        if i != j and (i, j) not in seen and (j, i) not in seen:
            seen.add((i, j))
            p2p(names[i], names[j], "core", rng.choice((80, 120, 150, 200, 400)), CORE_MTU, CORE_MTU,
                circuit=f"CORE-{len(seen):03d}")
    k = site_j = host_k = 0
    customers = {}
    for cust in sc.get("customers", []):
        customers[cust["name"]] = {"sites": []}
        for s in cust["sites"]:
            site_j += 1
            site = f"{cust['name']}-s{site_j}"
            cpes = []
            for c in range(s.get("cpes", 1)):
                k += 1
                name = f"ce{k:02d}.{cust['name']}"
                lan = f"172.{20 + c}.{site_j}.0/24"
                b.node(name, "cpe", loopback=f"10.255.1.{k}", index=100 + k, site=site, customer=cust["name"],
                       lan=lan, lan_ip=lan.replace(".0/24", ".1"), exports_flows=True)
                ia, iz = p2p(name, s["attach"][c], "access", 50, EDGE_MTU, EDGE_MTU,
                             circuit=f"ACC-{k:03d}", provider=s.get("carrier", "Carrier-A"))
                b.nodes[name]["uplink_if"] = ia
                cpes.append(name)
            il = s.get("interlink")
            if il and len(cpes) == 2:                    # CPE - customer switches - CPE
                chain = [cpes[0]]
                for w in range(il.get("switches", 2)):
                    sw = f"sw{w + 1}.{site}"
                    b.node(sw, "switch", site=site, customer=cust["name"], port_mtu=il.get("switch_mtu", 1500))
                    chain.append(sw)
                chain.append(cpes[1])
                state["m"] += 1
                m = state["m"]
                ips = (f"10.0.{m // 128}.{2 * (m % 128)}/31", f"10.0.{m // 128}.{2 * (m % 128) + 1}/31")
                for x, y in zip(chain, chain[1:]):
                    ix, iy = b.next_if(x), b.next_if(y)
                    # Linux virtual links accept 4 bytes above the MTU (room for a VLAN tag),
                    # exactly one MPLS label; a real switch port does not, so emulate the
                    # nominal limit strictly with MTU - 4
                    strict = il.get("switch_mtu", 1500) - 4
                    xm = EDGE_MTU if x in cpes else strict
                    ym = EDGE_MTU if y in cpes else strict
                    b.link(x, ix, ips[0] if x == cpes[0] else None, y, iy, ips[1] if y == cpes[1] else None,
                           "interlink", a_mtu=xm, b_mtu=ym)
                for cpe in cpes:
                    ifn = next(i for i, v in b.nodes[cpe]["interfaces"].items() if v["kind"] == "interlink")
                    other = cpes[1] if cpe == cpes[0] else cpes[0]
                    b.nodes[cpe]["interfaces"][ifn].update(metric=500, isis=True, no_padding=True, far=other)
                    b.nodes[cpe]["interlink_if"] = ifn
            host_k += 1
            h = f"host{host_k}"
            b.node(h, "host", site=site, customer=cust["name"], ip=f"172.20.{site_j}.10",
                   gateway=f"172.20.{site_j}.1", attachments=[])
            for c, cpe in enumerate(cpes):
                lan = b.nodes[cpe]["lan"]
                ic, ih = b.next_if(cpe), b.next_if(h)
                b.link(cpe, ic, lan.replace(".0/24", ".1/24"), h, ih, lan.replace(".0/24", ".10/24"), "client")
                b.nodes[cpe]["client_if"] = ic
                b.nodes[h]["attachments"].append({"if": ih, "cpe": cpe, "gateway": lan.replace(".0/24", ".1"),
                                                  "role": "primary" if c == 0 else "alternate"})
            customers[cust["name"]]["sites"].append({"site": site, "cpes": cpes, "host": h})
    return b.topo(customers=customers)


def frr_conf(name, n, topo, sc):
    lg = sc.get("logging", {})
    idx = n["index"]
    out = ["frr defaults traditional", f"hostname {name}", f"log syslog {lg.get('frr_level', 'informational')}",
           "service integrated-vtysh-config", "!",
           "interface lo", f" ip address {n['loopback']}/32", " ip router isis CORE", " isis passive", "!"]
    ldp_ifs = []
    for ifn, i in n["interfaces"].items():
        out += [f"interface {ifn}", f" description {i['kind']} to {i.get('far', i['peer'])}"]
        if i.get("ip"):
            out.append(f" ip address {i['ip']}")
        if i.get("isis"):
            out += [" ip router isis CORE", " isis network point-to-point", f" isis metric {i['metric']}",
                    " isis hello-interval 2", " isis hello-multiplier 4"]
            if i.get("no_padding"):
                out.append(" no isis hello padding")
            ldp_ifs.append(ifn)
        out.append("!")
    out += ["router isis CORE", f" net 49.0001.0000.0000.{idx:04d}.00", " is-type level-2-only",
            " metric-style wide", " lsp-mtu 1400", " log-adjacency-changes", "!"]
    rrs = [(k, v) for k, v in topo["nodes"].items() if v.get("reflector")]
    out += [f"router bgp {ASN}", f" bgp router-id {n['loopback']}", " bgp log-neighbor-changes",
            " no bgp default ipv4-unicast"]
    peers = []
    if n.get("reflector"):
        peers = [(k, v, True) for k, v in topo["nodes"].items()
                 if v["role"] in ("backbone", "cpe") and k != name]
    else:
        peers = [(k, v, False) for k, v in rrs]
    for k, v, _ in peers:
        out += [f" neighbor {v['loopback']} remote-as {ASN}", f" neighbor {v['loopback']} description {k}",
                f" neighbor {v['loopback']} update-source lo", f" neighbor {v['loopback']} timers 3 9"]
    out.append(" address-family ipv4 unicast")
    if n["role"] == "cpe":
        out.append(f"  network {n['lan']}")
    for k, v, client in peers:
        out.append(f"  neighbor {v['loopback']} activate")
        if client and not v.get("reflector"):
            out.append(f"  neighbor {v['loopback']} route-reflector-client")
        if n["role"] == "cpe":
            out.append(f"  neighbor {v['loopback']} next-hop-self")
    out += [" exit-address-family", "!"]
    # LDP goes last: its block needs bare "exit" lines, which end config reading
    # in every daemon that does not know the block
    out += ["mpls ldp", f" router-id {n['loopback']}", " address-family ipv4",
            f"  discovery transport-address {n['loopback']}"]
    for i in ldp_ifs:
        out += [f"  interface {i}", "  exit"]
    out += [" exit-address-family", "exit", "!"]
    return "\n".join(out) + "\n"


def files(topo, sc):
    out = {}
    for name, n in topo["nodes"].items():
        if n["role"] in ("backbone", "cpe"):
            boot = ["sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0 "
                    "net.mpls.platform_labels=1048575 net.ipv4.tcp_l3mdev_accept=1 2>/dev/null",
                    # the routers' own TCP sessions (BGP, LDP) recover from a path that silently
                    # drops full-size packets; customer hosts do not have this
                    "sysctl -qw net.ipv4.tcp_mtu_probing=2 net.ipv4.tcp_base_mss=1200",
                    "sysctl -qw net.mpls.conf.lo.input=1"]
            boot += [f"sysctl -qw net.mpls.conf.{i}.input=1" for i, v in n["interfaces"].items() if v.get("isis")]
            out[name] = {"frr/frr.conf": frr_conf(name, n, topo, sc), "frr/daemons": DAEMONS,
                         "frr/vtysh.conf": "service integrated-vtysh-config\n", "boot": boot}
        elif n["role"] == "switch":                       # customer switch: a bridge with its own port MTU
            ports = list(n["interfaces"])
            out[name] = {"boot": ["ip link add br0 type bridge 2>/dev/null; ip link set br0 up",
                                  *[f"ip link set {p} master br0 up" for p in ports],
                                  f"ip link set br0 mtu {n['port_mtu'] - 4}"]}
        else:                                             # host: primary via the first CPE, alternate via the second
            boot = []
            for a in n["attachments"]:
                ip = topo["nodes"][name]["interfaces"][a["if"]]["ip"]
                boot += [f"ip addr replace {ip} dev {a['if']}",
                         f"ip route replace 172.16.0.0/12 via {a['gateway']} dev {a['if']} "
                         f"metric {10 if a['role'] == 'primary' else 20}"]
            out[name] = {"boot": boot}
    return out
