"""Background state: the noise a healthy production estate always shows.

A scenario's "background" block is expanded, from the run seed, into ordinary
faults marked {"background": true} (graders ignore them). Everything here is
chosen so the network keeps the same reachability: it touches only HA-standby
ends and never the sites named in the scenario's grading rubric ("protected").

  "background": {
    "tunnel_down_frac": 0.1,     # share of tunnels down for the whole run (standby ends)
    "flapping_lines": 1,         # standby ISP lines that go down periodically
    "flapping_lines_frac": 0.1,  #   or: this share of standby lines (at least 1); overrides the count
    "flap_period_s": 60, "flap_down_s": 12,
    "lossy_lines": 1, "lossy_loss_pct": 30,   # standby lines with loss (tunnels show "slow")
    "log_noise": true,           # unrelated daemon chatter on every gateway
    "until_s": 300,              # how long periodic noise is scheduled for
    "decoys": true,              # look-alikes of incident faults on other sites (below)
    "decoy_window_s": [60, 1400] # when decoys happen (seconds after traffic start)
  }

Decoys resemble the incident faults but are not the cause: an OSPF adjacency
stuck on an MTU mismatch over a redundant mesh tunnel (persistent, routing
unaffected); a site whose OSPF routes were not installed for a few minutes,
then recovered; a routing daemon that crashed and came back on a standby;
a standby gateway that lost power and came back; a short loss episode on a
master's line. They carry {"decoy": true} as well as {"background": true}.
"""
import random

LOG_TEMPLATES = [
    ("dhcpd", "DHCPDISCOVER from 3c:22:fb:{a:02x}:{b:02x}:{c:02x} via {lan}: network {net}: no free leases"),
    ("dhcpd", "DHCPREQUEST for {host} from 9c:b6:d0:{a:02x}:{b:02x}:{c:02x} via {lan}: unknown lease {host}"),
    ("fwlog", "DROP IN={lan} OUT={wan} SRC={host} DST=198.51.100.{a} PROTO=UDP SPT=5353 DPT=5353"),
    ("fwlog", "DROP IN={wan} SRC=203.0.113.{a} DST={wanip} PROTO=TCP SPT={p} DPT=23"),
    ("nurse", "health check disk_usage: /var/log at 8{d}% (warning threshold 80%)"),
    ("ntpd", "no reply from 198.51.100.{a}, trying next server"),
    ("charon", "{d:02d}[NET] error writing to socket: Network is unreachable"),
    ("kernel", "nf_conntrack: expectation table full"),
    ("sshd", "Connection closed by 203.0.113.{a} port {p} [preauth]"),
]


def protected_devices(sc, topo):
    """Devices of the sites the incident is about (from the grading rubric)."""
    devs = {c["device"] for c in (sc.get("grading") or {}).get("causes", [])}
    sites = {topo["nodes"][d].get("site") for d in devs if d in topo["nodes"]}
    return {n for n, x in topo["nodes"].items() if x.get("site") in sites} | devs


def generate(sc, topo, seed):
    bg = sc.get("background")
    if not bg or topo.get("kind") != "sdwan":
        return []
    rng = random.Random(f"background-{seed}")
    prot = protected_devices(sc, topo)
    nodes = topo["nodes"]
    standby = {n for n, x in nodes.items() if x.get("cluster_prio") == 2 and n not in prot}
    until = bg.get("until_s", 300)
    out = []

    def add(**f):
        out.append(dict(f, background=True))

    # tunnels down: the standby end's GRE interface goes down
    tun = [t for t in topo["tunnels"] if (t["a"] in standby or t["b"] in standby)
           and not ({t["a"], t["b"]} & prot)]
    k = min(len(tun), round(bg.get("tunnel_down_frac", 0) * len(topo["tunnels"])))
    for t in rng.sample(tun, k):
        end, ifn = (t["a"], t["a_if"]) if t["a"] in standby else (t["b"], t["b_if"])
        add(type="link_down", target=f"{end}:{ifn}", at_s=0, duration_s=None)
    # standby ISP lines: some flap, some are lossy
    lines = sorted((n, ln["if"]) for n in standby for ln in nodes[n]["lines"] if not ln["inactive"])
    rng.shuffle(lines)
    nflap = bg.get("flapping_lines", 0)
    if "flapping_lines_frac" in bg:
        nflap = max(1, round(bg["flapping_lines_frac"] * len(lines))) if lines else 0
    nloss = bg.get("lossy_lines", 0)
    for n, ifn in lines[:nflap]:
        period, down = bg.get("flap_period_s", 60), bg.get("flap_down_s", 12)
        t = rng.uniform(0, period)
        while t < until:
            add(type="link_down", target=f"{n}:{ifn}", at_s=round(t, 1), duration_s=down)
            t += period * rng.uniform(0.7, 1.3)
    for n, ifn in lines[nflap:nflap + nloss]:
        add(type="link_loss", target=f"{n}:{ifn}", at_s=0, duration_s=None,
            params={"loss_pct": bg.get("lossy_loss_pct", 30)})
    if bg.get("decoys"):
        out += _decoys(topo, prot, rng, bg)
    if bg.get("log_noise"):
        for n, x in nodes.items():
            if x["role"] == "gateway":
                add(type="log_noise", target=n, at_s=0, duration_s=None,
                    params={"seed": rng.getrandbits(16), "mean_interval_s": bg.get("log_interval_s", 8)})
    return out


def _decoys(topo, prot, rng, bg):
    nodes = topo["nodes"]
    lo, hi = bg.get("decoy_window_s", [60, 1400])
    when = lambda: round(rng.uniform(lo, hi), 1)
    masters = sorted(n for n, x in nodes.items() if x["role"] == "gateway" and n not in prot
                     and x.get("cluster_prio") in (1, None))
    standby = sorted(n for n, x in nodes.items() if x.get("cluster_prio") == 2 and n not in prot)
    out = []

    def add(**f):
        out.append(dict(f, background=True, decoy=True))
    # 1. persistent ExStart on a redundant tunnel: a mesh tunnel between two masters
    mesh = [t for t in topo["tunnels"] if t["partition"] != "regional-primary"
            and not t["partition"].startswith("regional") and t["a"] in masters and t["b"] in masters]
    if mesh:
        t = rng.choice(mesh)
        add(type="if_mtu", target=f"{t['a']}:{t['a_if']}", at_s=when(), duration_s=None,
            params={"mtu": 1400})
    # 2. routes learned but not installed on another site's master, recovered after a few minutes
    if masters:
        add(type="fib_install_block", target=rng.choice(masters), at_s=when(),
            duration_s=rng.choice([120, 180, 240]), params={"proto": "ospf"})
    # 3. ospfd crash with failed restarts on a standby, recovered
    if standby:
        add(type="daemon_kill", target=rng.choice(standby), at_s=when(),
            duration_s=rng.choice([90, 150]), params={"daemon": "ospfd"})
    # 4. a standby loses power and comes back
    if len(standby) > 1:
        add(type="node_down", target=rng.choice(standby), at_s=when(), duration_s=rng.choice([30, 60]))
    # 5. a loss episode on a master's ISP line
    if masters:
        m = rng.choice(masters)
        ln = next(l for l in nodes[m]["lines"] if not l["inactive"])
        add(type="link_loss", target=f"{m}:{ln['if']}", at_s=when(), duration_s=rng.choice([60, 120]),
            params={"loss_pct": rng.choice([5, 10, 20])})
    return out


def log_noise_script(node, params):
    """Shell loop (busybox ash) emitting unrelated syslog lines on a gateway."""
    lan = node.get("lan_if", "eth1")
    wan = node["lines"][0]["if"] if node.get("lines") else "eth2"
    wanip = node["lines"][0]["ip"] if node.get("lines") else "0.0.0.0"
    net = ".".join(node.get("lan_ip", "172.16.0.1").split(".")[:3])
    rng = random.Random(params.get("seed", 0))
    msgs = []
    for _ in range(40):
        prog, tpl = rng.choice(LOG_TEMPLATES)
        msgs.append((prog, tpl.format(a=rng.randrange(1, 255), b=rng.randrange(256), c=rng.randrange(256),
                                      d=rng.randrange(10), p=rng.randrange(1024, 65535), lan=lan, wan=wan,
                                      wanip=wanip, net=f"{net}.0/24",
                                      host=f"{net}.{rng.randrange(20, 250)}")))
    mean = max(1, int(params.get("mean_interval_s", 8)))
    body = "\n".join(f"  {i}) logger -t {p} '{m}' ;;" for i, (p, m) in enumerate(msgs))
    return (f"while :; do\n case $((RANDOM % {len(msgs)})) in\n{body}\n esac\n"
            f" sleep $((RANDOM % {2 * mean} + 1))\ndone")
