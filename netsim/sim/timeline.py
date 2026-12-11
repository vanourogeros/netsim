"""One shared timeline of events for the record-only part of a backbone.

The inventory around an emulated backbone lists customer routers that are not
running (netsim/sim/inventory.py). This module decides what happens to them:
a short list of events on their access lines and on the routers themselves,
drawn once from the run seed. Every tool answer about those routers, about
the port of the (emulated) backbone router they hang off, and about the BGP
sessions the (emulated) route reflectors hold with them is derived from this
one list, so the two ends of a line and the different tools tell one story.

Events
  line_down   the access line is down from start to end
  flap        the same, short; chronic flappers repeat it
  reboot      the customer router restarts: line down, then uptime counts from end
  bgp_reset   the router's BGP sessions drop with the line up
  errors      the line stays up and corrupts packets (input errors on both ends)
  backlog     long-standing state that predates the window: router unreachable
              for days, or BGP idle for days with the line up

Protocol model. No protocol is simulated; state follows from the line by
dependency rules with delays (DELAYS). The delays are measured on the
emulated network (scripts/calibrate_protocols.py writes protocol_delays.json
from line outages of several lengths and router restarts), so record-only
routers react the way the running ones do:
  line down      both ends at the same instant
  IS-IS, LDP     down with the line, up `igp_up` seconds after it returns
  BGP            drops `bgp_hold` seconds after the line went down, even when the
                 line is already back (measured: a 4 s outage still drops it);
                 only outages under `survives_below_s` are assumed to pass. It
                 returns at the later of line-back + `bgp_follow` and
                 drop + `bgp_retry` (the reconnect timer).
  restart        the router's sessions close within `restart_bgp_down` and
                 return `restart_bgp_up` after it is back
What this cannot produce is a fault that emerges from forwarding, such as
packets of one size being lost on a detour; that needs the emulation.
"""
import bisect
import hashlib
import json
import math
import os
import random

DELAYS = {"igp_up": [0.1, 0.5], "bgp_hold": [6.0, 9.0], "bgp_follow": [2.0, 3.5], "bgp_retry": [24.0, 36.0],
          "restart_bgp_down": [0.1, 0.5], "restart_bgp_up": [38.0, 46.0], "survives_below_s": 3.0}
_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "protocol_delays.json")
if os.path.exists(_FILE):
    with open(_FILE) as _f:
        DELAYS.update({k: v for k, v in json.load(_f).items() if k in DELAYS})

# estate-wide defaults; a scenario may override them under "sim"
DEFAULTS = {"events_per_hour": 2.0, "flappers": 1, "flap_gap_s": 600, "backlog_unreachable": 0.02,
            "backlog_bgp_idle": 0.05}
MIX = (("line_down", 0.3), ("reboot", 0.1), ("bgp_reset", 0.25), ("errors", 0.35))
STEP = 5.0


def _u(*parts):
    """Uniform [0,1) number fixed by its arguments."""
    h = hashlib.blake2b("|".join(str(p) for p in parts).encode(), digest_size=8).digest()
    return int.from_bytes(h, "big") / 2 ** 64


def _between(lo_hi, *parts):
    return lo_hi[0] + (lo_hi[1] - lo_hi[0]) * _u(*parts)


class Timeline:
    def __init__(self, cpes, reflectors, seed, t0, t1, cfg=None):
        """cpes: inventory records of monitored record-only routers (name, pe, pe_if, loopback, ...).
        reflectors: [(name, loopback)] of the route reflectors. The window is [t0, t1]."""
        self.cfg = dict(DEFAULTS, **(cfg or {}))
        self.seed, self.t0, self.t1 = seed, t0, t1
        self.cpes = {c["netbox"]: c for c in cpes}       # keyed by the inventory name
        self.reflectors = list(reflectors)
        self.events = []
        self._generate()
        self.events.sort(key=lambda e: (e["start"], e["cpe"]))
        self.line, self.igp, self.bgp, self.err, self.boot, self.why = {}, {}, {}, {}, {}, {}
        for e in self.events:
            self._derive(e)
        for d in (self.line, self.igp, self.bgp, self.err):
            for k in d:
                d[k] = _merge(d[k])

    # ------------------------------------------------------------ generation
    def _generate(self):
        rng = random.Random(f"timeline-{self.seed}")
        names = sorted(self.cpes)
        if not names:
            return
        span = self.t1 - self.t0

        def add(kind, cpe, start, end, **extra):
            c = self.cpes[cpe]
            self.events.append(dict(kind=kind, cpe=cpe, pe=c["pe"], pe_if=c["pe_if"], start=start, end=end, **extra))
        # long-standing state from before the window
        for n in names:
            u = rng.random()
            if u < self.cfg["backlog_unreachable"]:
                add("backlog", n, self.t0 - rng.uniform(2, 60) * 86400, None, what="unreachable")
            elif u < self.cfg["backlog_unreachable"] + self.cfg["backlog_bgp_idle"]:
                add("backlog", n, self.t0 - rng.uniform(2, 60) * 86400, None, what="bgp_idle")
        quiet = [n for n in names if not any(e["cpe"] == n for e in self.events)]
        # chronic flappers: the same few lines open most alarms
        for n in rng.sample(quiet, min(int(self.cfg["flappers"]), len(quiet))):
            t = self.t0 + rng.uniform(0, self.cfg["flap_gap_s"])
            while t < self.t1:
                d = rng.uniform(4, 45)
                add("flap", n, t, t + d)
                t += d + rng.expovariate(1 / self.cfg["flap_gap_s"])
            quiet.remove(n)
        # everything else, spread over the estate
        k = _poisson(rng, self.cfg["events_per_hour"] * span / 3600)
        for _ in range(k):
            if not quiet:
                break
            n = rng.choice(quiet)
            quiet.remove(n)
            kind = rng.choices([m[0] for m in MIX], [m[1] for m in MIX])[0]
            t = self.t0 + rng.uniform(0.05, 0.9) * span
            if kind == "line_down":
                add(kind, n, t, t + rng.lognormvariate(math.log(240), 0.9))
            elif kind == "reboot":
                add(kind, n, t, t + rng.uniform(60, 180))
            elif kind == "bgp_reset":
                add(kind, n, t, t + rng.uniform(20, 60))
            else:
                add(kind, n, t, t + rng.uniform(120, 1500), rate=round(rng.lognormvariate(math.log(3), 1.0), 2))

    def _derive(self, e):
        n, s, end = e["cpe"], e["start"], e["end"]
        inf = float("inf")
        key = (self.seed, n, round(s, 3))
        if e["kind"] in ("line_down", "flap", "reboot") or (e["kind"] == "backlog" and e["what"] == "unreachable"):
            self.line.setdefault(n, []).append((s, end if end is not None else inf))
            self.igp.setdefault(n, []).append((s, end + _between(DELAYS["igp_up"], "igp", *key) if end is not None else inf))
            if e["kind"] == "reboot":                 # the router's own sessions close at once
                drop = s + _between(DELAYS["restart_bgp_down"], "hold", *key)
                back = end + _between(DELAYS["restart_bgp_up"], "bgp", *key)
                self.why[(n, drop)] = "closed"
                self.bgp.setdefault(n, []).append((drop, back))
            elif end is None or end - s >= DELAYS["survives_below_s"]:
                drop = s + _between(DELAYS["bgp_hold"], "hold", *key)
                back = inf if end is None else max(end + _between(DELAYS["bgp_follow"], "bgp", *key),
                                                    drop + _between(DELAYS["bgp_retry"], "retry", *key))
                self.why[(n, drop)] = "hold"
                self.bgp.setdefault(n, []).append((drop, back))
            if e["kind"] == "reboot":
                self.boot.setdefault(n, []).append(end)
        elif e["kind"] == "bgp_reset" or e["kind"] == "backlog":
            self.bgp.setdefault(n, []).append((s, end if end is not None else inf))
        elif e["kind"] == "errors":
            self.err.setdefault(n, []).append((s, end, e["rate"]))

    # ----------------------------------------------------------------- state
    def line_up(self, cpe, t):
        return not _inside(self.line.get(cpe, ()), t)

    def igp_up(self, cpe, t):
        return not _inside(self.igp.get(cpe, ()), t)

    def bgp_up(self, cpe, t):
        return not _inside(self.bgp.get(cpe, ()), t)

    def error_rate(self, cpe, t):
        """Input errors per second seen on both ends of the line."""
        for s, e, rate in self.err.get(cpe, ()):
            if s <= t < e:
                return round(rate * (0.6 + 0.8 * _u("err", cpe, int(t // STEP))), 2)
        return 0.0

    def uptime(self, cpe, t):
        boots = [b for b in self.boot.get(cpe, ()) if b <= t]
        if boots:
            return t - boots[-1]
        return t - self.t0 + (3 + 400 * _u("uptime", self.seed, cpe)) * 86400

    def traffic(self, cpe, t):
        """(bits/s towards the customer router, bits/s from it); zero while the line is down."""
        if not self.line_up(cpe, t):
            return 0.0, 0.0
        base = 2e5 * math.exp(4.5 * _u("base", self.seed, cpe))          # 0.2 to 18 Mbit/s
        b = int(t // 60)
        w = (t % 60) / 60
        lvl = lambda d: (1 - w) * _u(d, cpe, b) + w * _u(d, cpe, b + 1)
        jit = lambda d: 0.9 + 0.2 * _u(d, cpe, int(t // STEP))
        return (round(base * (0.6 + 0.8 * lvl("in")) * jit("ji"), 2),
                round(base * 0.25 * (0.6 + 0.8 * lvl("out")) * jit("jo"), 2))

    def grid(self, name, a, b):
        """Sample times of one host between a and b, every STEP seconds with its own phase."""
        ph = STEP * _u("phase", self.seed, name)
        k = math.ceil((max(a, self.t0) - self.t0 - ph) / STEP)
        out = []
        while self.t0 + ph + k * STEP <= b:
            out.append(self.t0 + ph + k * STEP)
            k += 1
        return out

    def changes(self, table, cpe, a, b):
        """[(t, up)] transitions of one derived state inside [a, b]."""
        out = []
        for s, e in table.get(cpe, ()):
            if a <= s <= b:
                out.append((s, False))
            if e != float("inf") and a <= e <= b:
                out.append((e, True))
        return sorted(out)

    def describe(self):
        """Ground-truth listing, for the run directory and the judge."""
        return [dict(e, start_s=round(e["start"] - self.t0, 1),
                     end_s=None if e["end"] is None else round(e["end"] - self.t0, 1)) for e in self.events]


def _merge(iv):
    if iv and len(iv[0]) == 3:
        return sorted(iv)
    out = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def _inside(iv, t):
    if not iv:
        return False
    i = bisect.bisect_right(iv, (t, float("inf"))) - 1
    return i >= 0 and iv[i][0] <= t < iv[i][1]


def _poisson(rng, lam):
    k, p, lim = 0, 1.0, math.exp(-lam)
    while True:
        p *= rng.random()
        if p <= lim:
            return k
        k += 1
