"""Fault injection: general mechanisms, scheduled relative to traffic start.

A scenario lists faults as
  {"type": ..., "target": ..., "at_s": 30, "duration_s": 60, "params": {...}}
`duration_s` null means the fault lasts until the end of the run. Targets are
"node:ifname" for interface faults, "node" for node faults, and
"node:peer_node" for a BGP session. What actually happened (applied/reverted
times, commands, errors) is written back to ground_truth.json.

Faults fall into two families:
  network faults    change what the network does (loss, link down, hung daemon, ...)
  telemetry faults  change what the observer sees (a node's stream goes silent,
                    or counters freeze), the network itself is untouched.
"""
import base64
import threading
import time

from .background import log_noise_script
from .sdwan import TUNNEL_MTU
from .util import dexec

NETWORK = {"link_down", "link_loss", "link_delay", "link_rate", "if_mtu", "proto_drop", "bgp_session_shutdown",
           "daemon_freeze", "daemon_kill", "route_blackhole", "fib_install_block", "node_down"}
TELEMETRY = {"telemetry_silence", "counters_freeze"}
NOISE = {"log_noise"}               # background chatter, see background.py
TYPES = NETWORK | TELEMETRY | NOISE
STREAMS = ("counters", "flows", "syslog", "probes", "metrics")
FRR_ROLES = ("spine", "leaf", "gateway", "backbone", "cpe")
DAEMONS = ("bgpd", "ospfd", "isisd", "ldpd", "zebra", "staticd")
# proto_drop: ingress filter on one interface for one kind of control packet
# (u32 offsets assume a 20-byte IP header; OSPF packet type is the 2nd OSPF byte)
PROTO_MATCH = {
    "ospf_dbd": "match ip protocol 89 0xff match u8 2 0xff at 21",      # database description
    "ospf_hello": "match ip protocol 89 0xff match u8 1 0xff at 21",
    "ospf_lsu": "match ip protocol 89 0xff match u8 4 0xff at 21",
    "ospf_all": "match ip protocol 89 0xff",
    "bgp": "match ip protocol 6 0xff match ip dport 179 0xffff",
    "icmp": "match ip protocol 1 0xff",
}
ONE_SHOT = set()                  # events with nothing to revert (none yet)


def validate(faults, topo):
    """Raise ValueError on the first malformed fault."""
    nodes = topo["nodes"]
    for i, f in enumerate(faults):
        where = f"fault {i} ({f.get('type')})"
        if f.get("type") not in TYPES:
            raise ValueError(f"{where}: unknown type; known: {sorted(TYPES)}")
        if not isinstance(f.get("at_s"), (int, float)) or f["at_s"] < 0:
            raise ValueError(f"{where}: at_s must be a number >= 0")
        if f.get("duration_s") is not None and f["duration_s"] <= 0:
            raise ValueError(f"{where}: duration_s must be > 0 or null")
        node, _, rest = str(f.get("target", "")).partition(":")
        if node not in nodes:
            raise ValueError(f"{where}: unknown node {node!r}")
        t, p = f["type"], f.get("params", {})
        ifs = nodes[node]["interfaces"]
        if t in ("link_loss", "link_delay", "link_rate"):
            if rest not in ifs or ifs[rest]["kind"] == "tunnel":
                raise ValueError(f"{where}: target must be node:ifname of a link (not a tunnel)")
        elif t in ("link_down", "if_mtu", "proto_drop"):
            if rest not in ifs:
                raise ValueError(f"{where}: target must be node:ifname")
        elif t == "bgp_session_shutdown":
            if rest not in {i["peer"] for i in ifs.values() if i["kind"] == "fabric"}:
                raise ValueError(f"{where}: target must be node:bgp_peer_node")
        elif t in ("daemon_freeze", "daemon_kill", "route_blackhole", "fib_install_block") and nodes[node]["role"] not in FRR_ROLES:
            raise ValueError(f"{where}: target must be a router running FRR")
        if t == "log_noise" and nodes[node]["role"] != "gateway":
            raise ValueError(f"{where}: target must be a gateway")
        if t in ONE_SHOT and f.get("duration_s") is not None:
            raise ValueError(f"{where}: one-shot fault, duration_s must be null")
        if t == "proto_drop" and p.get("what") not in PROTO_MATCH:
            raise ValueError(f"{where}: params.what in {sorted(PROTO_MATCH)}")
        if t == "if_mtu" and not 68 <= p.get("mtu", 0) <= 9000:
            raise ValueError(f"{where}: params.mtu in [68, 9000]")
        if t in ("daemon_freeze", "daemon_kill") and p.get("daemon", "bgpd") not in DAEMONS:
            raise ValueError(f"{where}: params.daemon in {DAEMONS}")
        if t == "fib_install_block" and p.get("proto") not in ("ospf", "bgp", "static"):
            raise ValueError(f"{where}: params.proto in ospf|bgp|static")
        if t == "link_loss" and not 0 < p.get("loss_pct", 0) <= 100:
            raise ValueError(f"{where}: params.loss_pct in (0, 100]")
        if t == "link_delay" and p.get("delay_ms", 0) <= 0:
            raise ValueError(f"{where}: params.delay_ms > 0")
        if t == "link_rate" and p.get("rate_mbit", 0) <= 0:
            raise ValueError(f"{where}: params.rate_mbit > 0")
        if t == "route_blackhole" and "prefix" not in p:
            raise ValueError(f"{where}: params.prefix required")
        if t == "telemetry_silence" and not set(p.get("streams", STREAMS)) <= set(STREAMS):
            raise ValueError(f"{where}: params.streams subset of {STREAMS}")


class Injector:
    def __init__(self, topo, sc, gt, col, log, save):
        self.topo, self.sc, self.gt, self.col, self.log, self.save = topo, sc, gt, col, log, save
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.active = {}            # index -> fault record
        self.thread = None

    # netem settings an interface has with no fault; link faults add to them
    def _netem(self, overrides):
        link = self.sc["link"]
        p = {"rate_mbit": link["rate_mbit"], "delay_ms": link.get("delay_ms", 0),
             "loss_pct": 0, **overrides}
        s = f"rate {p['rate_mbit']}mbit limit {link['queue_pkts']}"
        if p["delay_ms"]:
            s = f"delay {p['delay_ms']}ms {p.get('jitter_ms', 0)}ms " + s
        if p["loss_pct"]:
            s = f"loss {p['loss_pct']}% " + s
        return s

    def _link_state(self, node, ifn):
        """Combined netem overrides from every active link fault on node:ifn."""
        over = {}
        for f in self.active.values():
            if f["target"] == f"{node}:{ifn}" and f["type"] in ("link_loss", "link_delay", "link_rate"):
                over.update(f.get("params", {}))
        return over

    def _commands(self, f, apply):
        """Commands for fault f. With params.staged the change is only written to
        the node's boot config (an edited, not yet deployed change): it takes
        effect at the node's next boot, and stays across later boots."""
        cmds = self._commands_now(f, apply)
        p = f.get("params", {})
        if not p.get("staged") or f["type"] == "if_mtu":     # if_mtu stages itself
            return cmds
        mark = f"# local change {f['index']}"
        out = []
        for node, cmd in cmds:
            if apply:
                b64 = base64.b64encode(f"{cmd} {mark}\n".encode()).decode()
                out.append((node, f"echo {b64} | base64 -d >> /etc/gwos/boot.sh"))
            else:
                out.append((node, f"sed -i '/{mark}$/d' /etc/gwos/boot.sh; {cmd}"))
        return out

    def _commands_now(self, f, apply):
        """Return [(node, shell command)] that apply or revert fault f."""
        t, p = f["type"], f.get("params", {})
        node, _, rest = f["target"].partition(":")
        n = self.topo["nodes"][node]
        if t == "link_down":
            if apply:
                return [(node, f"ip link set dev {rest} down")]
            return [(node, f"ip link set dev {rest} up; "
                           "[ -f /etc/gwos/routes.sh ] && sh /etc/gwos/routes.sh >/dev/null 2>&1; true")]
        if t == "if_mtu":
            # persist: also written to the node's boot config, so it survives a reboot.
            # staged: only written to the boot config (an edited, undeployed change);
            # it takes effect at the node's next boot.
            i = n["interfaces"][rest]
            orig = i.get("mtu") or (TUNNEL_MTU if i["kind"] == "tunnel" else self.topo["mtu"])
            mark = f"# local change {f['index']}"
            cmd = f"ip link set dev {rest} mtu {p['mtu'] if apply else orig}"
            if p.get("staged") and apply:
                cmd = "true"
            if p.get("persist") or p.get("staged"):
                cmd += (f"; echo 'ip link set dev {rest} mtu {p['mtu']} {mark}' >> /etc/gwos/boot.sh" if apply
                        else f"; sed -i '/{mark}$/d' /etc/gwos/boot.sh")
            return [(node, cmd)]
        if t == "proto_drop":
            pref = 100 + f["index"]
            if apply:
                return [(node, f"tc qdisc add dev {rest} ingress 2>/dev/null; "
                               f"tc filter add dev {rest} parent ffff: pref {pref} protocol ip u32 "
                               f"{PROTO_MATCH[p['what']]} action drop")]
            return [(node, f"tc filter del dev {rest} parent ffff: pref {pref} 2>/dev/null; true")]
        if t == "node_down":
            return [(node, f"netsim-power {'off' if apply else 'on'}")]
        if t == "daemon_kill":
            # The daemon dies and every restart crashes (watchfrr keeps retrying
            # with backoff and logs "Failed to start"); the binary is swapped for
            # a stub that segfaults, the real one is kept aside.
            d = p.get("daemon", "bgpd")
            b, keep = f"/usr/lib/frr/{d}", f"/usr/lib/frr/.{d}.orig"
            if apply:
                return [(node, f"[ -e {keep} ] || mv {b} {keep}; "
                               f"printf '#!/bin/sh\\nkill -SEGV $$\\n' > {b}; chmod 755 {b}; "
                               f"kill -KILL $(cat /var/run/frr/{d}.pid)")]
            return [(node, f"[ -e {keep} ] && mv {keep} {b}; "
                           f"pgrep -f '^{b} ' >/dev/null || (. /usr/lib/frr/frrcommon.sh; daemon_start {d}) "
                           f">/dev/null 2>&1 </dev/null; sleep 1; sh /etc/gwos/ha-apply.sh >/dev/null 2>&1; true")]
        if t == "fib_install_block":
            # zebra keeps the routes in the RIB but installs none: a zebra route-map
            # pushed as configuration (also in the intended config, so comparing
            # intended and running config shows nothing unusual)
            rm = p.get("route_map", "RM-OSPF-IN")
            lines = [f"route-map {rm} deny 10", f"ip protocol {p['proto']} route-map {rm}"]
            intended = p.get("in_intended_config", True)
            if apply:
                cmd = f"vtysh -c 'conf t' -c '{lines[0]}' -c '{lines[1]}'"
                if intended:
                    cmd += "".join(f"; printf '%s\\n!\\n' '{l}' >> /etc/frr/frr.conf" for l in lines)
                return [(node, cmd)]
            cmd = f"vtysh -c 'conf t' -c 'no {lines[1]}' -c 'no route-map {rm}'"
            if intended:
                cmd += "".join(f"; sed -i '/^{l}$/d' /etc/frr/frr.conf" for l in lines)
            return [(node, cmd)]
        if t in ("link_loss", "link_delay", "link_rate"):
            # caller has already updated self.active, so this reflects the new state
            return [(node, f"tc qdisc change dev {rest} root netem {self._netem(self._link_state(node, rest))}")]
        if t == "bgp_session_shutdown":
            peer = self.topo["nodes"][rest]
            ip = next(i["ip"] for i in peer["interfaces"].values() if i["peer"] == node).split("/")[0]
            no = "" if apply else "no "
            return [(node, f"vtysh -c 'conf t' -c 'router bgp {n['asn']}' -c '{no}neighbor {ip} shutdown'")]
        if t == "daemon_freeze":
            # SIGSTOP: the process stays alive (watchfrr sees no exit) but stops
            # answering; peers drop the session at hold-timer expiry.
            d = p.get("daemon", "bgpd")
            return [(node, f"kill -{'STOP' if apply else 'CONT'} $(cat /var/run/frr/{d}.pid)")]
        if t == "route_blackhole":
            # A FIB entry the control plane does not show in BGP: the more
            # specific route wins and silently drops matching traffic.
            return [(node, f"ip route {'add' if apply else 'del'} blackhole {p['prefix']} proto static metric 0")]
        if t == "log_noise":
            if apply:
                b64 = base64.b64encode(log_noise_script(n, p).encode()).decode()
                return [(node, f"echo {b64} | base64 -d > /run/gwos/lognoise.sh; "
                               "nohup sh /run/gwos/lognoise.sh >/dev/null 2>&1 </dev/null & "
                               "echo $! > /run/gwos/lognoise.pid")]
            return [(node, "kill $(cat /run/gwos/lognoise.pid) 2>/dev/null; true")]
        if t in NETWORK | NOISE:
            raise ValueError(f"no commands for fault type {t}")
        return []                    # telemetry faults act in the collectors

    def _set(self, i, f, apply):
        with self.lock:
            if apply:
                self.active[i] = f
            else:
                self.active.pop(i, None)
            if f["type"] in TELEMETRY or f["type"] == "node_down":
                self.col.set_masks(list(self.active.values()))
            cmds = self._commands(f, apply)
        out = []
        for node, cmd in cmds:
            p = dexec(self.topo, node, cmd, check=False, timeout=150)
            out.append({"node": node, "cmd": cmd, "rc": p.returncode,
                        "err": (p.stderr or "").strip()[:300] or None})
        return out

    def _record(self, i, **kw):
        self.gt["faults"][i].update(kw)
        self.save()

    def start(self, t0):
        self.t0 = t0
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def _loop(self):
        events = []
        for i, f in enumerate(self.gt["faults"]):
            events.append((f["at_s"], 1, i))
            if f.get("duration_s") is not None and f["type"] not in ONE_SHOT:
                events.append((f["at_s"] + f["duration_s"], 0, i))
        for at, apply, i in sorted(events):      # reverts before applies at equal times
            if self.stop.wait(max(0, self.t0 + at - time.time())):
                return
            f = self.gt["faults"][i]
            ts = round(time.time(), 3)
            res = self._set(i, f, bool(apply))
            self.log(f"fault {i} {f['type']} {f['target']} {'applied' if apply else 'reverted'}: {res}")
            ok = all(r["rc"] == 0 for r in res) and (bool(res) or f["type"] not in NETWORK | NOISE)
            if not ok:
                self.log(f"fault {i} {f['type']}: command failed")
            self._record(i, **({"t_applied": ts, "apply": res, "apply_ok": ok} if apply
                               else {"t_reverted": ts, "revert": res, "revert_ok": ok}))

    def shutdown(self):
        """Stop scheduling; faults still active are recorded as lasting to the end
        of the run (the lab is destroyed with them in place)."""
        self.stop.set()
        if self.thread:
            self.thread.join(timeout=5)
        ts = round(time.time(), 3)
        for i in list(self.active):
            self._record(i, t_reverted=None, active_at_end=ts)
