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
LOG_RATE_PER_MIN = 0.5      # background log lines per gateway per minute


def _h(*parts):
    return int.from_bytes(hashlib.blake2b("|".join(map(str, parts)).encode(), digest_size=8).digest(), "big")


def _u(*parts):
    return _h(*parts) / 2.0 ** 64


class Estate:
    def __init__(self, seed, n_sites, taken_sites=()):
        self.seed, self.sites, self.devices = seed, {}, {}
        rng = random.Random(f"estate-{seed}")
        letters = "bcdefghjklmnprstvw"
        names = []
        while len(names) < n_sites:
            s = "".join(rng.choice(letters) + rng.choice("aeiou") + rng.choice(letters))
            if s not in names and s not in taken_sites and s != "hq":
                names.append(s)
        k = 0
        for i, name in enumerate(names):
            region = i // 40
            hub = i % 40 == 0
            ha = hub or rng.random() < 0.55
            lines = 2 if rng.random() < 0.5 else 1
            lan = f"10.{64 + i // 250}.{i % 250}.0/24"
            site = {"name": name, "region": f"region-{region + 1}", "hub": hub, "ha": ha, "lan": lan,
                    "gateways": []}
            for inst in ([1, 2] if ha else [1]):
                k += 1
                dev = f"{name}-{inst}"
                site["gateways"].append(dev)
                self.devices[dev] = {
                    "device": dev, "role": "gateway", "site": name, "region": site["region"],
                    "ha": {1: "primary (clusterPrio=1)", 2: "secondary (clusterPrio=2)"}[inst] if ha
                          else "none (single gateway)",
                    "inst": inst, "is_ha": ha, "router_id": f"10.254.{k // 250}.{k % 250 + 1}",
                    "lan": lan, "lan_vip": lan.replace(".0/24", ".1"), "lines": lines, "hub": hub}
            self.sites[name] = site
        # tunnels: every spoke gateway to both gateways of its region's hub, on each line
        self.tunnels = {d: [] for d in self.devices}
        n = 5000
        by_region = {}
        for s in self.sites.values():
            by_region.setdefault(s["region"], []).append(s)
        for region, ss in by_region.items():
            hubs = [g for s in ss if s["hub"] for g in s["gateways"]]
            for s in ss:
                if s["hub"]:
                    continue
                for g in s["gateways"]:
                    for line in range(1, self.devices[g]["lines"] + 1):
                        for hgw in hubs:
                            n += 1
                            part = f"{region}-{'primary' if line == 1 else 'secondary'}"
                            for me, other in ((g, hgw), (hgw, g)):
                                self.tunnels[me].append({"tunnel": f"t{n}", "iface": f"gre{n}",
                                                         "remote_host": other, "partition": part,
                                                         "line": line if me == g else 1})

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
        if _u(self.seed, "line-dead", dev, line) < 0.12 and line > 1:
            return False                                           # provisioned, not in use
        i, _, _ = self._episode(("line", dev, line), t, 6)
        return _u(self.seed, "line", dev, line, i) > 0.004

    def tunnel_status(self, dev, tun, t):
        """0 up, 1 slow, 3 down (tmon semantics), consistent on both ends' lines."""
        a, b = sorted((dev, tun["remote_host"]))
        if _u(self.seed, "tun-dead", tun["tunnel"]) < 0.035:
            return 3                                               # long-term down
        for d in (dev, tun["remote_host"]):
            ln = tun["line"] if d == dev else 1
            if not self.line_up(d, ln, t):
                return 3
        i, _, _ = self._episode(("tun", tun["tunnel"]), t, 3)
        u = _u(self.seed, "tun", tun["tunnel"], i)
        return 3 if u < 0.015 else 1 if u < 0.0225 else 0

    def neighbor_state(self, dev, tun, t):
        """OSPF state name towards the tunnel peer, or None (no adjacency: a standby end)."""
        if not (self.is_master(dev, t) and self.is_master(tun["remote_host"], t)):
            return None
        if self.tunnel_status(dev, tun, t) == 3:
            return None
        i, _, _ = self._episode(("nbr", tun["tunnel"]), t, 2)
        u = _u(self.seed, "nbr", tun["tunnel"], i)
        return "ExStart" if u < 0.001 else "Init" if u < 0.002 else "Full"

    # --------------------------------------------------------------- metrics
    def metric_names(self):
        return {"ha_state": ["state"], "daemon_up": ["daemon"], "ospf_neighbor": ["iface", "neighbor_id"],
                "ospf_neighbors_total": [], "tunnel_status": ["iface", "partition", "remote_host", "tunnel"],
                "tunnel_loss_pct": ["iface", "partition", "remote_host", "tunnel"],
                "line_probe_up": ["iface", "line_id"], "route_total": ["proto", "table"],
                "ipsec_ike_sa_up": ["iface", "remote_host", "tunnel"], "host_cpu_idle_pct": [],
                "host_mem_used_pct": [], "pathsel_link_state": ["iface", "line_id"]}

    def samples(self, name, dev, t, otto=True):
        """[(labels, value)] for one metric on one virtual device at time t."""
        d = self.devices[dev]
        tl = self.tunnels[dev]
        if name == "ha_state":
            st = "standalone" if not d["is_ha"] else "master" if self.is_master(dev, t) else "backup"
            return [({"state": st}, 1.0)]
        if name == "daemon_up":
            return [({"daemon": x}, 1.0) for x in ("zebra", "ospfd", "staticd", "keepalived")[:4 if d["is_ha"] else 3]]
        if name in ("tunnel_status", "tunnel_loss_pct", "ipsec_ike_sa_up"):
            out = []
            for x in tl:
                st = self.tunnel_status(dev, x, t)
                lab = {"tunnel": x["tunnel"], "iface": x["iface"], "remote_host": x["remote_host"]}
                if name != "ipsec_ike_sa_up":
                    lab["partition"] = x["partition"]
                v = st if name == "tunnel_status" else (100.0 if st == 3 else 25.0 if st == 1 else 0.0) \
                    if name == "tunnel_loss_pct" else float(st != 3)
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
        if name in ("line_probe_up", "pathsel_link_state"):
            out = []
            for ln in range(1, d["lines"] + 1):
                up = self.line_up(dev, ln, t)
                lab = {"line_id": f"LINE-{_h(dev, ln) % 900000 + 100000}", "iface": f"eth{ln + 1}"}
                out.append((lab, float(up) if name == "line_probe_up" else (0.0 if up else 2.0)))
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

    # ------------------------------------------------------------------ logs
    def log_lines(self, dev, minute, facts):
        """Background log lines of one gateway in one minute bucket (deterministic)."""
        rng = random.Random(_h(self.seed, "log", dev, minute))
        n = sum(1 for _ in range(3) if rng.random() < LOG_RATE_PER_MIN / 3)
        out = []
        net = facts.get("lan", "10.0.0.0/24").rsplit(".", 2)[0]
        for _ in range(n):
            sev, prog, msg = rng.choice(_TEMPLATES)
            msg = msg.format(a=rng.randrange(1, 250), b=rng.randrange(1, 250), c=rng.randrange(1, 9),
                             p=rng.randrange(1024, 65000), net=net, t=rng.randrange(5001, 9000),
                             ms=rng.randrange(120, 900))
            out.append({"ts": minute * 60 + rng.random() * 60, "node": dev, "program": prog,
                        "severity": sev, "msg": msg})
        return out


_TEMPLATES = [
    (4, "dhcpd", "DHCPDISCOVER from 3c:22:fb:{a:02x}:{b:02x}:1c via eth1: network {net}.0.0/24: no free leases"),
    (6, "dhcpd", "DHCPACK on {net}.{a}.{b} to 9c:b6:d0:{a:02x}:{b:02x}:1f via eth1"),
    (4, "fwlog", "DROP IN=eth1 OUT=eth2 SRC={net}.{a}.{b} DST=198.51.100.{a} PROTO=UDP SPT=5353 DPT=5353"),
    (4, "fwlog", "DROP IN=eth2 SRC=203.0.113.{a} DST=198.18.{b}.2 PROTO=TCP SPT={p} DPT=23"),
    (6, "fwlog", "ACCEPT IN=eth1 OUT=eth2 SRC={net}.{a}.{b} DST=198.51.100.{b} PROTO=TCP SPT={p} DPT=443"),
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
]
