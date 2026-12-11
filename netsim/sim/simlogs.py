"""Syslog lines that follow from the shared timeline (netsim/sim/timeline.py).

One event produces lines on every device that would notice it: the customer
router, the backbone router port it hangs off, and the route reflectors. The
wording is the routing software's own, copied from what the emulated routers
log for the same transitions, so derived and measured lines look alike.
"""
from .timeline import _u

ADJ = "[Q7SVW-YVKRH] %ADJCHANGE: Adjacency to {peer} ({ifn}) for level-2 changed from {a} to {b}, {why}"
BGP_NOTE = "[HZN6M-XRM1G] %NOTIFICATION: sent to neighbor {ip} 4/0 (Hold Timer Expired) 0 bytes "
BGP_DOWN = "[PXVXG-TFNNT] %ADJCHANGE: neighbor {ip}({name}) in vrf default Down {why}"
BGP_UP = "[N9HHH-F8H1M] %ADJCHANGE: neighbor {ip}({name}) in vrf default Up"
BGP_EOR = "[M59KS-A3ZXZ] bgp_update_receive_eor: rcvd End-of-RIB for IPv4 Unicast from {ip} in vrf default"


def records(tl, pids=None):
    pids = pids or {}
    out = []

    def log(ts, node, program, msg):
        pid = pids.get((node, program)) or 30 + int(70 * _u("pid", tl.seed, node, program))
        out.append({"ts": ts, "node": node, "facility": 3, "severity": 6, "program": program, "pid": pid, "msg": msg})
    inf = float("inf")
    for name, c in tl.cpes.items():
        pe, pe_if = c["pe"], c["pe_if"]
        dead = {s for s, e in tl.line.get(name, ()) if e == inf}       # an unreachable router logs nothing
        for s, e in tl.igp.get(name, ()):
            jit = 0.1 * _u("j", name, s)
            log(s + jit, pe, "isisd", ADJ.format(peer=name, ifn=pe_if, a="Up", b="Down", why="circuit is being brought down"))
            if s not in dead:
                log(s + 0.05 + jit, name, "isisd", ADJ.format(peer=pe, ifn="eth1", a="Up", b="Down",
                                                               why="circuit is being brought down"))
            if e != inf:
                for node, peer, ifn in ((pe, name, pe_if), (name, pe, "eth1")):
                    log(e - 0.4 + jit, node, "isisd", ADJ.format(peer=peer, ifn=ifn, a="Unknown", b="Initializing",
                                                                 why="unspecified"))
                    log(e + jit, node, "isisd", ADJ.format(peer=peer, ifn=ifn, a="Initializing", b="Up", why="unspecified"))
        line_starts = [s for s, _ in tl.line.get(name, ())]
        for s, e in tl.bgp.get(name, ()):
            by_line = tl.why.get((name, s)) == "hold"                  # dropped by the hold timer after a line loss
            silent = any(ls in dead for ls in line_starts if ls <= s)
            for k, (rr, rr_ip) in enumerate(tl.reflectors):
                j = 0.2 * _u("b", name, s, rr)
                if by_line:
                    log(s + j, rr, "bgpd", BGP_NOTE.format(ip=c["loopback"]))
                    log(s + j + 0.01, rr, "bgpd", BGP_DOWN.format(ip=c["loopback"], name=name, why="BGP Notification send"))
                    if not silent:
                        log(s + j + 0.02, name, "bgpd", BGP_NOTE.format(ip=rr_ip))
                        log(s + j + 0.03, name, "bgpd", BGP_DOWN.format(ip=rr_ip, name=rr, why="BGP Notification send"))
                else:                                                  # the customer router closed its sessions
                    log(s + j, rr, "bgpd", BGP_DOWN.format(ip=c["loopback"], name=name, why="Peer closed the session"))
                if e != inf:
                    log(e + j, rr, "bgpd", BGP_UP.format(ip=c["loopback"], name=name))
                    log(e + j + 0.5, rr, "bgpd", BGP_EOR.format(ip=c["loopback"]))
                    log(e + j + 0.05, name, "bgpd", BGP_UP.format(ip=rr_ip, name=rr))
                    log(e + j + 0.55, name, "bgpd", BGP_EOR.format(ip=rr_ip))
    out = [r for r in out if r["ts"] >= tl.t0]      # the log store keeps nothing from before the window
    out.sort(key=lambda r: r["ts"])
    return out
