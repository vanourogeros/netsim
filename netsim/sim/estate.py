"""Simulated estate: sites, history and telemetry layers that are not emulated.

First piece of the cheap model N-hat. Nothing is stored: every answer is a pure
function of (seed, device, series, time), computed when a tool asks for it, so
days of history for hundreds of gateways cost nothing until queried and the
same query always returns the same data.

What it adds behind the agent tools (netsim/agent/tools.py, profile "estate"):
  - virtual sites of the same customer in other regions, with their own hubs
    (never tunnelled to emulated gateways, so emulated device state stays true)
  - their metrics, with production-like background: ~9.5% of tunnel ends down,
    ~0.75% slow, ~0.2% of adjacencies not Full, occasional line outages
  - log noise for every gateway (virtual ones, and emulated ones before the
    lab existed), newest first
  - layers the emulation lacks, for all gateways: IPsec SA state, host CPU and
    memory, path-selection link state; for emulated gateways they are derived
    from real telemetry so they never contradict it

State model: a series is piecewise constant over episodes of a series-specific
length; its value in an episode is a hash of (seed, series, episode index).
"""
import hashlib
import random

HOUR = 3600.0
STATE_CODE = {"Full": 7, "ExStart": 5, "Init": 3, "2-Way": 4}
DERIVED = {
    "ipsec_ike_sa_up": "1 if the IKE SA of the tunnel is established. labels: tunnel, iface, remote_host",
    "host_cpu_idle_pct": "CPU idle percentage of the gateway",
    "host_mem_used_pct": "memory in use, percent",
    "pathsel_link_state": "path selection view of an ISP line: 0 ok, 1 brownout, 2 outage. labels: line_id, iface",
}
# platform-internal metric names: the store holds thousands; the useful ones must be searched for
_CAT_A = ["nstat", "node", "proxy", "icap", "ids", "dns", "dhcp", "bwc", "conntrack", "disk", "diskio", "net",
          "kernel", "mem", "swap", "processes", "strongswan", "charon", "pathsel", "linkmon2", "tmon2", "frrmon",
          "wan", "ha_corosync", "ha_pcmk", "mail", "ztna", "cvpn", "nurse", "telegraf", "logship", "patch"]
_CAT_B = ["bytes", "packets", "errors", "drops", "sessions", "requests", "latency_ms", "queue_len", "retries",
          "timeouts", "cache_hits", "cache_misses", "open_fds", "threads", "restarts", "rx", "tx", "state",
          "last_change", "config_generation", "rekeys", "failures", "inflight", "utilisation_pct", "limit"]
_CAT_C = ["total", "rate", "current", "max", "p50", "p99", "in", "out"]
_CAT_D = ["", "_v4", "_v6", "_lan"]
CATALOGUE = sorted({f"{a}_{b}_{c}{d}" for a in _CAT_A for b in _CAT_B for c in _CAT_C for d in _CAT_D})  # 25,600 names

MISSABLE = ("tunnel_rtt_ms", "ha_state", "line_probe", "host_", "ipsec_ike_sa_up", "route_total")

# tuned against the production overview with scripts/estate_scorecard.py
REGION_SIZE, MESH_C, MESH_SIGMA, TUN_DEAD = 150, 0.08, 1.5, 0.04

LOG_RATE_PER_MIN = 0.5      # background log lines per gateway per minute


def _h(*parts):
    return int.from_bytes(hashlib.blake2b("|".join(map(str, parts)).encode(), digest_size=8).digest(), "big")


def _u(*parts):
    return _h(*parts) / 2.0 ** 64


class Estate:
    """Topology is drawn once from the seed (a few thousand tunnels, cheap); all
    state over time is computed on demand."""

    def __init__(self, seed, n_sites, taken_sites=(), log_rate=LOG_RATE_PER_MIN):
        self.seed, self.sites, self.devices = seed, {}, {}
        self.log_rate = log_rate          # background lines per gateway per minute
        rng = random.Random(f"estate-{seed}")
        letters = "bcdefghjklmnprstvw"
        names = []
        while len(names) < n_sites:
            s = "".join(rng.choice(letters) + rng.choice("aeiou") + rng.choice(letters))
            if s not in names and s not in taken_sites and s != "hq":
                names.append(s)
        region_size = REGION_SIZE
        k = 0
        for i, name in enumerate(names):
            region = i // region_size
            hub = i % region_size < 2                      # two hub sites per region
            ha = hub or rng.random() < 0.52                # ~53% of sites run an HA pair
            u = rng.random()
            lines = 1 if u < 0.45 else 2 if u < 0.92 else 3
            lan = f"10.{64 + i // 250}.{i % 250}.0/24"
            site = {"name": name, "region": f"region-{region + 1}", "hub": hub, "ha": ha, "lan": lan,
                    "gateways": [], "lines": lines,
                    # sociability: how densely the site is meshed inside its region (long tail)
                    "weight": 3.0 if hub else rng.lognormvariate(0.0, MESH_SIGMA)}
            for inst in ([1, 2] if ha else [1]):
                k += 1
                dev = f"{name}-{inst}"
                site["gateways"].append(dev)
                self.devices[dev] = {
                    "device": dev, "role": "gateway", "site": name, "region": site["region"],
                    "ha": {1: "primary (clusterPrio=1)", 2: "secondary (clusterPrio=2)"}[inst] if ha
                          else "none (single gateway)",
                    "inst": inst, "is_ha": ha, "router_id": f"10.254.{k // 250}.{k % 250 + 1}",
                    "lan": lan, "lan_vip": lan.replace(".0/24", ".1"), "lines": lines, "hub": hub,
                    # some hosts lack whole metric families (not configured, or exporter broken)
                    "missing": rng.choice(MISSABLE) if rng.random() < 0.06 else None}
            self.sites[name] = site
        self.tunnels = {d: [] for d in self.devices}
        self._n = 5000
        by_region = {}
        for s in self.sites.values():
            by_region.setdefault(s["region"], []).append(s)
        hubs_all = []
        for region, ss in sorted(by_region.items()):
            hubs = [s for s in ss if s["hub"]]
            hubs_all += hubs
            spokes = [s for s in ss if not s["hub"]]
            W = sum(s["weight"] for s in spokes) or 1.0
            for s in spokes:                               # hub-and-spoke on every line the spoke has
                for h in hubs:
                    for line in range(1, min(s["lines"], 2) + 1):
                        self._connect(s, h, f"{region}-{'primary' if line == 1 else 'secondary'}", line, 1, "ospf")
            for i, x in enumerate(spokes):                 # regional mesh, denser between sociable sites
                for y in spokes[i + 1:]:
                    if rng.random() < min(1.0, MESH_C * x["weight"] * y["weight"]):
                        self._connect(x, y, f"{region}-mesh", 1, 1, "ospf")
                        if x["lines"] > 1 and y["lines"] > 1 and rng.random() < 0.5:
                            self._connect(x, y, f"{region}-mesh-secondary", 2, 2, "ospf")
        for i, x in enumerate(hubs_all):                   # core: hubs of different regions, BGP only
            for y in hubs_all[i + 1:]:
                if x["region"] != y["region"]:
                    self._connect(x, y, "interregion-core", 1, 1, "bgp")

    def _connect(self, sa, sb, partition, la, lb, kind):
        for ga in sa["gateways"]:
            for gb in sb["gateways"]:
                self._n += 1
                for me, other, ml, ol in ((ga, gb, la, lb), (gb, ga, lb, la)):
                    self.tunnels[me].append({"tunnel": f"t{self._n}", "iface": f"gre{self._n}",
                                             "remote_host": other, "partition": partition,
                                             "line": ml, "rline": ol, "kind": kind})

    # ----------------------------------------------------------------- state
    def _episode(self, series, t, base_h):
        """Episode index and start time for a series with its own episode length."""
        length = base_h * HOUR * (0.5 + _u(self.seed, series, "len"))
        off = _u(self.seed, series, "off") * length
        i = int((t + off) // length)
        return i, i * length - off, length

    def is_master(self, dev, t):
        d = self.devices[dev]
        if not d["is_ha"]:
            return True
        i, _, _ = self._episode(("ha", d["site"]), t, 24 * 30)
        flipped = _u(self.seed, "ha", d["site"], i) < 0.03        # roles inverted for a while
        return (d["inst"] == 1) != flipped

    def line_up(self, dev, line, t):
        if line > 1 and _u(self.seed, "line-dead", dev, line) < 0.12:
            return False                                           # provisioned, not in use (~6% of all lines)
        unstable = _u(self.seed, "line-unstable", dev, line) < 0.06
        i, _, _ = self._episode(("line", dev, line), t, 1.5 if unstable else 6)
        return _u(self.seed, "line", dev, line, i) > (0.15 if unstable else 0.006)

    def tunnel_status(self, dev, tun, t):
        """tmon semantics: 0 up, 1 slow, 2 ISP outage, 3 down. Same answer from both ends
        except that an ISP outage is reported as 2 by the end whose line is out."""
        if _u(self.seed, "tun-dead", tun["tunnel"]) < TUN_DEAD:
            return 3                                               # long-term down, cause unknown
        if not self.line_up(dev, tun["line"], t):
            return 2
        if not self.line_up(tun["remote_host"], tun["rline"], t):
            return 3
        i, _, _ = self._episode(("tun", tun["tunnel"]), t, 3)
        u = _u(self.seed, "tun", tun["tunnel"], i)
        return 3 if u < 0.012 else 1 if u < 0.02 else 0

    def runs_ospf(self, dev, t):
        """Masters and standalone gateways; and the rare standby that also runs OSPF."""
        return self.is_master(dev, t) or _u(self.seed, "slave-ospf", dev) < 0.0015

    def neighbor_state(self, dev, tun, t):
        """OSPF state name towards the tunnel peer, or None: a standby end, a tunnel
        that is down, or a BGP-only core tunnel (up and peered, carries no OSPF)."""
        if tun["kind"] != "ospf":
            return None
        if not (self.runs_ospf(dev, t) and self.runs_ospf(tun["remote_host"], t)):
            return None
        if self.tunnel_status(dev, tun, t) >= 2:
            return None
        if _u(self.seed, "nbr-stuck", tun["tunnel"]) < 0.0006:
            return "ExStart"                                       # long-lived, on a redundant tunnel
        i, _, _ = self._episode(("nbr", tun["tunnel"]), t, 2)
        u = _u(self.seed, "nbr", tun["tunnel"], i)
        return "ExStart" if u < 0.0007 else "Init" if u < 0.0015 else "Full"

    def bgp_up(self, dev, tun, t):
        """Core peerings: about half are backup/standby peerings that are not established."""
        if _u(self.seed, "bgp-standby", tun["tunnel"]) < 0.47:
            return False
        return self.tunnel_status(dev, tun, t) < 2

    # --------------------------------------------------------------- metrics
    def metric_names(self):
        return {"ha_state": ["state"], "daemon_up": ["daemon"], "ospf_neighbor": ["iface", "neighbor_id"],
                "bgp_peer_up": ["peer", "peer_host"],
                "ospf_neighbors_total": [], "tunnel_status": ["iface", "partition", "remote_host", "tunnel"],
                "tunnel_loss_pct": ["iface", "partition", "remote_host", "tunnel"],
                "line_probe_up": ["iface", "line_id", "target"], "line_probe_rtt_ms": ["iface", "line_id", "target"],
                "tunnel_rtt_ms": ["iface", "partition", "remote_host", "tunnel"],
                "kernel_route_total": ["proto"], "route_total": ["proto", "table"],
                "ipsec_ike_sa_up": ["iface", "remote_host", "tunnel"], "host_cpu_idle_pct": [],
                "host_mem_used_pct": [], "pathsel_link_state": ["iface", "line_id"]}

    def samples(self, name, dev, t, otto=True):
        """[(labels, value)] for one metric on one virtual device at time t."""
        d = self.devices[dev]
        tl = self.tunnels[dev]
        if d["missing"] and name.startswith(d["missing"]):
            return []                                              # this host does not export the family
        if name == "bgp_peer_up":
            return [({"peer": self.devices[x["remote_host"]]["router_id"], "peer_host": x["remote_host"]},
                     float(self.bgp_up(dev, x, t))) for x in tl if x["kind"] == "bgp"]
        if name == "ha_state":
            st = "standalone" if not d["is_ha"] else "master" if self.is_master(dev, t) else "backup"
            return [({"state": st}, 1.0)]
        if name == "daemon_up":
            return [({"daemon": x}, 1.0) for x in ("zebra", "ospfd", "staticd", "keepalived")[:4 if d["is_ha"] else 3]]
        if name == "tunnel_rtt_ms":
            out = []
            for x in tl:
                if self.tunnel_status(dev, x, t) < 2:
                    i, _, _ = self._episode(("rtt", x["tunnel"]), t, 0.25)
                    base = 4 + 90 * _u(self.seed, "rtt", x["tunnel"]) ** 2
                    out.append(({"tunnel": x["tunnel"], "iface": x["iface"], "remote_host": x["remote_host"],
                                 "partition": x["partition"]},
                                round(base * (0.95 + 0.1 * _u(self.seed, "rtt", x["tunnel"], i)), 3)))
            return out
        if name == "kernel_route_total":
            nb = sum(1 for x in tl if self.neighbor_state(dev, x, t))
            n = 0 if not nb else 40 + _h(self.seed, d["region"]) % 60
            return [({"proto": "kernel"}, float(7 + len(tl)))] + ([({"proto": "ospf"}, float(n))] if n else [])
        if name in ("tunnel_status", "tunnel_loss_pct", "ipsec_ike_sa_up"):
            out = []
            for x in tl:
                st = self.tunnel_status(dev, x, t)
                lab = {"tunnel": x["tunnel"], "iface": x["iface"], "remote_host": x["remote_host"]}
                if name != "ipsec_ike_sa_up":
                    lab["partition"] = x["partition"]
                v = st if name == "tunnel_status" else (100.0 if st >= 2 else 25.0 if st == 1 else 0.0) \
                    if name == "tunnel_loss_pct" else float(st < 2 and _u(self.seed, "ike", x["tunnel"]) > 0.004)
                out.append((lab, float(v)))
            return out
        if name in ("ospf_neighbor", "ospf_neighbors_total"):
            out = []
            for x in tl:
                st = self.neighbor_state(dev, x, t)
                if st:
                    lab = {"neighbor_id": self.devices[x["remote_host"]]["router_id"], "iface": x["iface"]}
                    if otto:
                        out.append((lab, float(STATE_CODE[st])))
                    else:
                        out.append((dict(lab, state=st, peer_host=x["remote_host"]), 1.0))
            return [({}, float(len(out)))] if name == "ospf_neighbors_total" else out
        if name in ("line_probe_up", "line_probe_rtt_ms", "pathsel_link_state"):
            out = []
            for ln in range(1, d["lines"] + 1):
                up = self.line_up(dev, ln, t)
                lab = {"line_id": f"LINE-{_h(dev, ln) % 9000 + 1000}", "iface": f"eth{ln + 1}"}
                if name == "pathsel_link_state":
                    out.append((lab, 0.0 if up else 2.0))
                    continue
                for k in range(1, 10):                             # nine public resolvers per line
                    tl_ = dict(lab, target=f"198.18.255.{k}")
                    if name == "line_probe_up":
                        out.append((tl_, float(up)))
                    elif up:
                        i, _, _ = self._episode(("lrtt", dev, ln), t, 0.25)
                        out.append((tl_, round(2 + 30 * _u(self.seed, "lrtt", dev, ln) + _u(self.seed, "lrtt", dev, ln, i, k), 3)))
            return out
        if name == "route_total":
            nb = sum(1 for x in tl if self.neighbor_state(dev, x, t))
            n = 0 if not nb else 40 + _h(self.seed, d["region"]) % 60
            return [({"proto": "ospf", "table": "rib"}, float(n + 6)), ({"proto": "ospf", "table": "fib"}, float(n))]
        if name in ("host_cpu_idle_pct", "host_mem_used_pct"):
            return [({}, self.host_metric(name, dev, t))]
        return []

    def host_metric(self, name, dev, t):
        i, _, _ = self._episode((name, dev), t, 1)
        base = 55 + 40 * _u(self.seed, name, dev) if name == "host_cpu_idle_pct" else 30 + 35 * _u(self.seed, name, dev)
        return round(max(1.0, min(99.0, base + 8 * (_u(self.seed, name, dev, i) - 0.5))), 1)

    def series(self, name, dev, a, b, latest_only, otto=True, step_h=1.0):
        """{labels(tuple): [[t, v], ...]} sampled at episode-ish resolution, change points only."""
        times = [b] if latest_only else []
        if not latest_only:
            n = max(1, min(48, int((b - a) / (step_h * HOUR)) + 1))
            times = [a + (b - a) * i / n for i in range(n)] + [b]
        out = {}
        for t in times:
            for lab, v in self.samples(name, dev, t, otto):
                pts = out.setdefault(tuple(sorted(lab.items())), [])
                if not pts or pts[-1][1] != v or t == times[-1]:
                    pts.append([t, v])
        return out

    # ---------------------------------------------------------- flows, counters
    def flow_records(self, dev, minute, sampling=100):
        """Sampled flow records exported by one virtual gateway in one minute."""
        rng = random.Random(_h(self.seed, "flow", dev, minute))
        d = self.devices[dev]
        peers = [s for s in self.sites.values() if s["region"] == d["region"] and s["name"] != d["site"]]
        out = []
        for _ in range(rng.choice((0, 0, 1, 1, 2, 3))):
            other = rng.choice(peers)["lan"].replace(".0/24", f".{rng.randrange(10, 240)}")
            mine = d["lan"].replace(".0/24", f".{rng.randrange(10, 240)}")
            inbound = rng.random() < 0.5
            pk = max(1, int(rng.expovariate(1 / 12)))
            t1 = minute * 60 + rng.random() * 45
            out.append({"ts": t1 + 15, "node": dev, "in_if": "eth2" if inbound else "eth1",
                        "src": other if inbound else mine, "dst": mine if inbound else other,
                        "sport": rng.randrange(20000, 60000), "dport": rng.choice((443, 443, 5201, 445, 53, 22)),
                        "proto": rng.choice((6, 6, 6, 17)), "tos": 0, "tcp_flags": 24, "packets": pk,
                        "bytes": pk * rng.choice((64, 400, 1400, 1500)),
                        "t_first": round(t1, 3), "t_last": round(t1 + rng.random() * 14, 3), "sampling": sampling})
        return out

    def counter_rates(self, dev, ifn, t):
        """Rates on one interface around time t (per 5 s poll): mbps, pps."""
        i, _, _ = self._episode(("cnt", dev, ifn), t, 0.05)
        base = 0.2 + 12 * _u(self.seed, "cnt", dev, ifn) ** 2
        rx = base * (0.5 + _u(self.seed, "cnt", dev, ifn, i, "rx"))
        tx = base * (0.5 + _u(self.seed, "cnt", dev, ifn, i, "tx"))
        return round(rx, 3), round(tx, 3)

    # ------------------------------------------------------------------ logs
    # ---------------------------------------------------------------- alerts
    def alerts(self, dev, a, b):
        """Alert events of one virtual gateway in [a, b]: derived from line state for
        outages, drawn at the production mix for the rest. About a third cancel
        themselves (resolved before being ticketed)."""
        out = []
        d = self.devices[dev]
        for ln in range(1, d["lines"] + 1):
            _, start, length = self._episode(("line", dev, ln), a, 1.5 if _u(self.seed, "line-unstable", dev, ln) < 0.06 else 6)
            t, prev = start, None
            while t <= b:
                up = self.line_up(dev, ln, t + 1)
                if prev is True and not up and a <= t <= b:
                    flap = _u(self.seed, "line-unstable", dev, ln) < 0.06
                    out.append({"ts": t + 120, "device": dev, "type": "ISP flapping" if flap else "ISP outage",
                                "text": f"line eth{ln + 1}: all probes lost"})
                elif prev is False and up and a <= t <= b:
                    out.append({"ts": t + 60, "device": dev, "type": "ISP outage (recovered)",
                                "text": f"line eth{ln + 1}: probes answering again"})
                prev, t = up, t + length
        for day in range(int(a // 86400), int(b // 86400) + 1):
            rng = random.Random(_h(self.seed, "alert", dev, day))
            for _ in range(3):
                if rng.random() < 0.035:
                    typ, text = rng.choices(_ALERTS, weights=[w for w, _, _ in _ALERTS])[0][1:]
                    ts = day * 86400 + rng.random() * 86400
                    if a <= ts <= b:
                        out.append({"ts": ts, "device": dev, "type": typ, "text": text})
        for x in out:
            u = _u(self.seed, "alert-status", dev, int(x["ts"]))
            x["status"] = "cancelled (resolved before ticketing)" if u < 0.33 else "ticketed" if u < 0.82 else "open"
        return out

    def log_lines(self, dev, minute, facts):
        """Background log lines of one gateway in one minute bucket (deterministic)."""
        rng = random.Random(_h(self.seed, "log", dev, minute))
        k = max(3, int(self.log_rate * 3) + 1)
        n = sum(1 for _ in range(k) if rng.random() < self.log_rate / k)
        out = []
        net = facts.get("lan", "10.0.0.0/24").rsplit(".", 2)[0]
        for _ in range(n):
            if rng.random() < 0.3:                       # one of ~190 platform daemons
                prog = rng.choice(DAEMONS)
                sev, msg = rng.choice(_GENERIC)
            else:
                sev, prog, msg = rng.choice(_TEMPLATES)
            msg = msg.format(a=rng.randrange(1, 250), b=rng.randrange(1, 250), c=rng.randrange(1, 9),
                             p=rng.randrange(1024, 65000), net=net, t=rng.randrange(5001, 9000),
                             ms=rng.randrange(120, 900), z1=rng.choice(ZONES), z2=rng.choice(ZONES))
            out.append({"ts": minute * 60 + rng.random() * 60, "node": dev, "program": prog,
                        "severity": sev, "msg": msg})
        return out


ZONES = ["LAN", "Guest", "DMZ", "WLAN", "Printers", "Production", "Management", "Surveillance",
         "Building", "Servers", "VoIP", "ClientVPN", "Internal"]
DAEMONS = sorted({f"{a}{b}" for a in ("proxy", "icap-av", "ids", "ndr", "dns", "dhcp-relay", "ztna", "cvpn", "mail",
                                      "bwc", "wanopt", "patch", "rollback", "telemetry", "logship", "auth", "casb",
                                      "tls-inspect", "url-filter", "ike-watchdog", "linkmon", "tmon", "pathd",
                                      "nurse", "dynip", "ntp", "snmp", "lldp", "hwmon", "raid", "smart", "cron")
                 for b in ("d", "-agent", "-watchdog", "-exporter", "-sync", "-helper")})        # 192 names
_GENERIC = [(6, "periodic task completed in {ms} ms"), (6, "config generation {t} loaded"),
            (5, "worker {c} restarted (exit code 0)"), (4, "queue length {a} above soft limit"),
            (4, "request to upstream timed out after {ms} ms, retrying"), (3, "failed to write state file: retry {c}"),
            (6, "heartbeat ok"), (4, "clock skew {ms} ms detected"), (6, "session table: {p} entries")]
_ALERTS = [(535, "ISP outage", "all probes lost on a line"), (250, "ISP flapping", "line flapping"),
           (150, "HA cluster down", "cluster peer unreachable"), (120, "DHCP config error", "DHCP configuration error"),
           (135, "site down", "all gateways of the site unreachable"), (175, "interface link up/down", "NIC link state changed"),
           (33, "T2EE tunnel down", "tunnel to external entity down"), (33, "all IPsec tunnels down", "all IPsec tunnels down on host"),
           (24, "WAN tunnel down", "WAN tunnel down"), (50, "HA role change", "HA:VRRP:SEC:MASTER"),
           (30, "DNS resolution", "DNS resolution failing"), (60, "resource", "memory or disk above threshold")]
_ALERTS = [a for a in _ALERTS if not a[1].startswith("ISP")]      # ISP alerts come from line state

_TEMPLATES = [
    (4, "dhcpd", "DHCPDISCOVER from 3c:22:fb:{a:02x}:{b:02x}:1c via eth1: network {net}.0.0/24: no free leases"),
    (6, "dhcpd", "DHCPACK on {net}.{a}.{b} to 9c:b6:d0:{a:02x}:{b:02x}:1f via eth1"),
    (4, "fwlog", "action=DROP section={t} rule=default zones={z1}->External SRC={net}.{a}.{b} DST=198.51.100.{a} PROTO=UDP SPT=5353 DPT=5353"),
    (4, "fwlog", "action=DROP section={t} rule=default zones=External->{z1} SRC=203.0.113.{a} DST=198.18.{b}.2 PROTO=TCP SPT={p} DPT=23"),
    (4, "fwlog", "action=DROP section={t} rule=default zones={z1}->{z2} SRC={net}.{a}.{b} DST={net}.{b}.{a} PROTO=TCP SPT={p} DPT=445"),
    (4, "fwlog", "action=REJECT section={t} rule=r{p} zones={z1}->{z2} SRC={net}.{a}.{b} DST={net}.{b}.{c} PROTO=TCP SPT={p} DPT=3389"),
    (6, "fwlog", "action=ACCEPT section={t} rule=r{p} zones={z1}->External SRC={net}.{a}.{b} DST=198.51.100.{b} PROTO=TCP SPT={p} DPT=443"),
    (6, "fwlog", "action=ACCEPT section={t} rule=r{p} zones={z1}->{z2} SRC={net}.{a}.{b} DST={net}.{c}.{a} PROTO=TCP SPT={p} DPT=443"),
    # path selection: looks like a fault, is configured behaviour
    (5, "path_decision", "link eth2 brownout detected (loss {c}%, rtt {ms} ms); member 'internet' is outage-only: no failover (applications: [])"),
    (5, "path_decision", "link eth2 brownout cleared; hold-down {a} s"),
    (4, "pacemaker-controld", "notice: State transition S_IDLE -> S_POLICY_ENGINE"),
    (6, "corosync", "[TOTEM ] A new membership was formed. Members joined: {c}"),
    (4, "nurse", "health check disk_usage: /var/log at 8{c}% (warning threshold 80%)"),
    (3, "nurse", "health check ntp_offset failed: offset {ms} ms exceeds 500 ms"),
    (4, "ntpd", "no reply from 198.51.100.{a}, trying next server"),
    (3, "charon", "{c:02d}[NET] error writing to socket: Network is unreachable"),
    (6, "charon", "{c:02d}[IKE] sending keep alive to 198.18.{a}.2[4500]"),
    (4, "charon", "{c:02d}[IKE] retransmit {c} of request with message ID {b}"),
    (6, "charon", "{c:02d}[IKE] CHILD_SA t{t} established with SPIs c{p:x}_i c{a:x}{b:x}_o"),
    (4, "kernel", "nf_conntrack: nf_conntrack: table full, dropping packet"),
    (6, "sshd", "Connection closed by 203.0.113.{a} port {p} [preauth]"),
    (3, "frrmon", "ospf consistency: {c} over-advertised route(s) in area 0.0.0.0"),
    (4, "tmon", "tunnel t{t} rtt {ms} ms above threshold"),
    (4, "linkmon", "probe 198.18.255.{c} via eth2 lost ({c} of 3)"),
    (5, "pathd", "decision: profile default member internet: no change (applications: [])"),
    # routing/HA daemon chatter, so a program filter does not single out emulated devices
    (3, "ospfd", "[TS11G-09SPQ][EC 100663301] zebra_interface_link_params_read: unknown ifindex 0, shouldn't happen"),
    (4, "zebra", "[HSYZM-HV7HF] Extended Error: Nexthop id does not exist"),
    (6, "watchfrr", "[YFT0P-5Q5YX] Forked background command [pid {p}]: /usr/lib/frr/watchfrr.sh restart ospfd"),
    (6, "watchfrr", "[QDG3Y-BY5TN] ospfd state -> up : connect succeeded"),
    (6, "Keepalived_vrrp", "(LAN) received lower priority ({a}) advert from {net}.{a}.{c} - discarding"),
    (5, "ha", "VRRP instance LAN: this node is now backup"),
    (5, "softflowd", "Exporting flows from eth{c} to [10.250.0.1]:2055"),
    (4, "softflowd", "Shutting down on user request"),
    (3, "watchfrr.sh", "Cannot stop ospfd: pid {p} not running"),
    (6, "Keepalived", "Reloading ..."),
    (4, "mgmtd", "[SHV5W-0VNGC] FD Limit set: 1048576 is stupidly large.  Is this what you intended?  Consider using --limit-fds"),
]
