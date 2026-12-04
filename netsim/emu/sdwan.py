"""SD-WAN overlay: sites with HA gateway pairs, ISP lines, GRE tunnels, OSPF.

Modelled on the managed SD-WAN estate in data/otto/network_overview_for_simulation.md:
  - a site has one gateway or an HA pair (<site>-1 primary, <site>-2 secondary);
    the pair shares the LAN and a VIP through VRRP (keepalived);
  - each gateway has its own ISP line(s) to the "inet" node; a line can be
    provisioned but inactive (its tunnels are then permanently down: background);
  - GRE tunnels per VPN partition (hub-and-spoke or mesh) on a chosen line;
  - OSPF area 0 over the tunnels, run only by the HA master (the standby keeps
    its tunnels up but passive, so it has no adjacencies), LANs advertised.

Addressing (from the scenario, deterministic):
  site s LAN          172.16.s.0/24   VIP .1, <site>-1 .2, <site>-2 .3, host .10
                                      (single gateway: .1, no VRRP)
  gateway k loopback  10.255.0.k/32   (OSPF router id)
  gateway k line j    198.18.k.4(j-1)/30, ISP .+1, gateway .+2
  resolvers           198.18.255.0/24 on inet loopback (link-monitor targets)
  tunnel n            10.100.(n // 128).2(n % 128)/31, interface gre<n> on both ends
"""
import ipaddress

from .topo import Builder

DAEMONS = """ospfd=yes
vtysh_enable=yes
zebra_options="  -A 127.0.0.1 -s 90000000"
mgmtd_options="  -A 127.0.0.1"
ospfd_options="  -A 127.0.0.1"
staticd_options="-A 127.0.0.1"
"""
TUNNEL_MTU = 1476
RESOLVERS = ["198.18.255.1", "198.18.255.2", "198.18.255.3"]


def build(sc):
    b = Builder(sc)
    osp = sc.get("ospf", {})
    sites = {}
    k = 0
    for s_idx, s in enumerate(sc["sites"], 1):
        members = [1, 2] if s.get("ha") else [1]
        lan = ipaddress.ip_network(f"172.16.{s_idx}.0/24")
        vip = str(lan[1])
        sites[s["name"]] = {"index": s_idx, "lan": str(lan), "vip": vip, "ha": bool(s.get("ha")),
                            "gateways": [], "host": None, "hub": False}
        for inst in members:
            k += 1
            name = f"{s['name']}-{inst}"
            lan_ip = str(lan[1 + inst]) if s.get("ha") else vip
            g = b.node(name, "gateway", site=s["name"], instance=inst,
                       cluster_prio=inst if s.get("ha") else None,
                       loopback=f"10.255.0.{k}", lan_ip=lan_ip, vip=vip,
                       index=k, lines=[], exports_flows=True)
            sites[s["name"]]["gateways"].append(name)
            g["lan_if"] = "eth1"
            for j in range(1, s.get("lines", 1) + 1):
                g["lines"].append({"line": j, "line_id": f"LINE-{k:03d}{j}", "if": None,
                                   "ip": None, "isp_ip": None,
                                   "inactive": j in s.get("inactive_lines", [])})
    b.node("inet", "isp", resolvers=RESOLVERS)
    # access links: the site host bridges its ports, so it is also the LAN segment
    for s_idx, s in enumerate(sc["sites"], 1):
        st = sites[s["name"]]
        h = f"host{s_idx}"
        b.node(h, "host", site=s["name"], ip=f"172.16.{s_idx}.10", gateway=st["vip"])
        st["host"] = h
        for i, gname in enumerate(st["gateways"], 1):
            g = b.nodes[gname]
            b.link(gname, "eth1", f"{g['lan_ip']}/24", h, f"eth{i}", None, "lan")
    # ISP lines
    for gname, g in list(b.nodes.items()):
        if g["role"] != "gateway":
            continue
        for ln in g["lines"]:
            net = ipaddress.ip_network(f"198.18.{g['index']}.{4 * (ln['line'] - 1)}/30")
            ln["if"], ln["ip"], ln["isp_ip"] = b.next_if(gname), str(net[2]), str(net[1])
            b.link(gname, ln["if"], f"{net[2]}/30", "inet", b.next_if("inet"), f"{net[1]}/30",
                   "wan", line_id=ln["line_id"], inactive=ln["inactive"])
            g["interfaces"][ln["if"]]["line_id"] = ln["line_id"]
    # tunnels per partition
    tunnels = []
    for p in sc.get("partitions", []):
        line = p.get("line", 1)
        if p["shape"] == "hub_spoke":
            for hub in p["hubs"]:
                sites[hub]["hub"] = True
            pairs = [(h, s) for h in p["hubs"] for s in p["spokes"]]
        elif p["shape"] == "mesh":
            ss = p["sites"]
            pairs = [(ss[i], ss[j]) for i in range(len(ss)) for j in range(i + 1, len(ss))]
        else:
            raise ValueError(f"partition {p['name']}: unknown shape {p['shape']!r}")
        cost = p.get("cost", osp.get("cost", 100))
        for sa, sb in pairs:
            for ga in sites[sa]["gateways"]:
                for gb in sites[sb]["gateways"]:
                    la, lb = _line(b.nodes[ga], line), _line(b.nodes[gb], line)
                    if la is None or lb is None:
                        continue
                    n = len(tunnels) + 1
                    base = ipaddress.ip_address(f"10.100.{n // 128}.{2 * (n % 128)}")
                    ifn = f"gre{n}"
                    t = {"id": f"t{n}", "partition": p["name"], "cost": cost,
                         "a": ga, "a_if": ifn, "a_ip": f"{base}/31", "a_line": la["line_id"],
                         "b": gb, "b_if": ifn, "b_ip": f"{base + 1}/31", "b_line": lb["line_id"],
                         "underlay": [la["ip"], lb["ip"]]}
                    tunnels.append(t)
                    for me, other, my_ip, peer_ip, ml, pl in ((ga, gb, t["a_ip"], t["b_ip"], la, lb),
                                                               (gb, ga, t["b_ip"], t["a_ip"], lb, la)):
                        b.nodes[me]["interfaces"][ifn] = {
                            "ip": my_ip, "peer": other, "peer_if": ifn, "kind": "tunnel",
                            "tunnel_id": t["id"], "partition": p["name"], "cost": cost,
                            "local": ml["ip"], "remote": pl["ip"], "line_id": ml["line_id"],
                            "peer_ip": peer_ip.split("/")[0]}
    return b.topo(sites=sites, tunnels=tunnels)


def _line(g, j):
    return next((ln for ln in g["lines"] if ln["line"] == min(j, len(g["lines"]))), None)


def frr_conf(name, g, sc):
    osp = sc.get("ospf", {})
    ha = g["cluster_prio"] is not None
    # production gateways log daemon lifecycle only: no adjacency changes, no
    # protocol warnings (scenario logging.frr_level / logging.adjacency_changes)
    lg = sc.get("logging", {})
    out = ["frr defaults traditional", f"hostname {name}", f"log syslog {lg.get('frr_level', 'errors')}",
           "service integrated-vtysh-config", "!",
           "interface lo", f" ip address {g['loopback']}/32", " ip ospf area 0", " ip ospf passive", "!",
           f"interface {g['lan_if']}", " description LAN", " ip ospf area 0", " ip ospf passive", "!"]
    for ifn, i in g["interfaces"].items():
        if i["kind"] != "tunnel":
            continue
        out += [f"interface {ifn}",
                f" description {i['tunnel_id']} to {i['peer']} ({i['partition']}, {i['line_id']})",
                " ip ospf area 0", " ip ospf network point-to-point",
                f" ip ospf hello-interval {osp.get('hello_s', 2)}",
                f" ip ospf dead-interval {osp.get('dead_s', 8)}",
                f" ip ospf cost {i['cost']}"]
        if ha:
            out.append(" ip ospf passive")      # until VRRP makes this member master
        out.append("!")
    out += ["router ospf", f" ospf router-id {g['loopback']}"]
    out += [" log-adjacency-changes detail"] if lg.get("adjacency_changes") else [" no log-adjacency-changes"]
    out.append("!")
    return "\n".join(out) + "\n"


def files(topo, sc):
    out = {}
    tun = {name: [(ifn, i) for ifn, i in n["interfaces"].items() if i["kind"] == "tunnel"]
           for name, n in topo["nodes"].items()}
    for name, n in topo["nodes"].items():
        if n["role"] == "gateway":
            out[name] = _gateway_files(name, n, topo, sc, tun[name])
        elif n["role"] == "isp":
            boot = ["sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0"]
            boot += [f"ip addr replace {r}/32 dev lo" for r in n["resolvers"]]
            boot += [f"ip addr replace {i['ip']} dev {ifn}" for ifn, i in n["interfaces"].items()]
            out[name] = {"boot": boot}
        else:   # host: bridge its ports, they form the site LAN
            ports = list(n["interfaces"])
            out[name] = {"boot": [
                "ip link add br0 type bridge 2>/dev/null; ip link set br0 up",
                *[f"ip link set {p} master br0 up" for p in ports],
                f"ip addr replace {n['ip']}/24 dev br0",
                f"ip route replace 172.16.0.0/12 via {n['gateway']}"]}
    return out


def _gateway_files(name, g, topo, sc, tunnels):
    ha = g["cluster_prio"] is not None
    # igmp_max_memberships: each OSPF interface joins 224.0.0.5; the default of 20
    # silently deafens a hub with more than 20 tunnels
    boot = ["sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 "
            "net.ipv4.conf.default.rp_filter=0",
            f"ip addr replace {g['loopback']}/32 dev lo",
            f"ip addr replace {g['lan_ip']}/24 dev {g['lan_if']}"]
    for ln in g["lines"]:
        tbl = 100 + ln["line"]
        boot += [f"ip addr replace {ln['ip']}/30 dev {ln['if']}",
                 f"ip link set dev {ln['if']} {'down' if ln['inactive'] else 'up'}",
                 f"ip rule del from {ln['ip']} 2>/dev/null; ip rule add from {ln['ip']} table {tbl}",
                 f"ip route replace default via {ln['isp_ip']} dev {ln['if']} table {tbl} 2>/dev/null || true",
                 # a dead line must not leak its traffic out of another line
                 f"ip route replace unreachable default metric 4000 table {tbl}"]
    first = next((ln for ln in g["lines"] if not ln["inactive"]), g["lines"][0])
    boot.append(f"ip route replace default via {first['isp_ip']} dev {first['if']} 2>/dev/null || true")
    for ifn, i in tunnels:
        boot += [f"ip link del {ifn} 2>/dev/null; "
                 f"ip tunnel add {ifn} mode gre local {i['local']} remote {i['remote']} ttl 64",
                 f"ip link set dev {ifn} mtu {TUNNEL_MTU} up",
                 f"ip addr replace {i['ip']} dev {ifn}"]
    files = {
        "frr/frr.conf": frr_conf(name, g, sc), "frr/daemons": DAEMONS,
        "frr/vtysh.conf": "service integrated-vtysh-config\n",
        "netsim/tunnels": "".join(f"{ifn} {i['peer_ip']}\n" for ifn, i in tunnels),
        "netsim/lines": "".join(f"{ln['if']} {ln['ip']}\n" for ln in g["lines"]),
        "netsim/resolvers": " ".join(RESOLVERS) + "\n",
    }
    # OSPF on tunnels follows the HA role: master (or standalone) forms adjacencies
    cmds = " ".join(f"-c 'interface {ifn}' -c \"$c\"" for ifn, _ in tunnels)
    files["netsim/ha-apply.sh"] = "\n".join([
        "#!/bin/sh",
        "st=$(cat /run/gwos/ha_state 2>/dev/null)",
        'case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac',
        f"for n in 1 2 3 4 5; do vtysh -c 'conf t' {cmds} >/dev/null 2>&1 && break; sleep 1; done" if tunnels else "true",
        ""])
    if ha:
        site = topo["sites"][g["site"]]
        peer = next(x for x in site["gateways"] if x != name)
        prio = 150 if g["cluster_prio"] == 1 else 100
        files["netsim/keepalived.conf"] = "\n".join([
            "global_defs {", f"  router_id {name}", "  script_user root", "}",
            "vrrp_instance LAN {", "  state BACKUP", f"  interface {g['lan_if']}",
            f"  virtual_router_id {50 + site['index']}", f"  priority {prio}",
            f"  advert_int {sc.get('ha', {}).get('advert_s', 1)}",
            f"  unicast_src_ip {g['lan_ip']}",
            f"  unicast_peer {{ {topo['nodes'][peer]['lan_ip']} }}",
            f"  virtual_ipaddress {{ {site['vip']}/24 dev {g['lan_if']} }}",
            '  notify_master "/bin/sh /etc/gwos/ha-notify.sh master"',
            '  notify_backup "/bin/sh /etc/gwos/ha-notify.sh backup"',
            '  notify_fault "/bin/sh /etc/gwos/ha-notify.sh fault"',
            "}", ""])
        files["netsim/ha-notify.sh"] = "\n".join([
            "#!/bin/sh", "echo \"$1\" > /run/gwos/ha_state",
            "logger -t ha \"VRRP instance LAN: this node is now $1\"",
            "sh /etc/gwos/ha-apply.sh", ""])
        boot += ["pkill -x keepalived; sleep 0.2",
                 "echo backup > /run/gwos/ha_state",
                 "sh /etc/gwos/ha-apply.sh",
                 "keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid "
                 "-r /run/gwos/vrrp.pid --log-facility=3"]
    else:
        boot += ["echo standalone > /run/gwos/ha_state", "sh /etc/gwos/ha-apply.sh"]
    files["boot"] = boot
    return files
