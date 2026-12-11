"""Device commands the way the research backbone exposes them: the agent first
searches a library of command templates, then runs one on a device. A guard
allows commands scoped to one entity (an interface, a neighbour, a destination)
and denies those that could enumerate a whole table (data/belnet cli_commands.jsonl).

The lab routers run FRR, not Junos: an allowed Junos-style command is answered
from the FRR output captured at analysis time, cut down to the entity asked
for. Output format therefore differs from Junos. Allowed commands with no
equivalent here time out, as real device calls sometimes do.
"""
import ipaddress
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = os.path.join(ROOT, "data", "belnet", "overview", "cli_commands.jsonl")
_cache = {}


def ledger():
    if "l" not in _cache:
        rows = []
        if os.path.exists(LEDGER):
            with open(LEDGER) as f:
                for line in f:
                    r = json.loads(line)
                    pat = re.escape(r["templated"])
                    pat = re.sub(r"<[^>]+>", r"\\S+", pat.replace(r"\<", "<").replace(r"\>", ">"))
                    rows.append((r["templated"], re.compile(pat + r"$", re.I), r["safety"], r.get("reason", "")))
        _cache["l"] = rows
    return _cache["l"]


def find(query, limit=40):
    try:
        rx = re.compile(query or ".", re.I)
    except re.error as e:
        return {"error": f"bad regular expression: {e}"}
    hits = [t for t, _, safety, _ in ledger() if safety == "allow" and rx.search(t)]
    return {"total": len(hits), "commands": hits[:limit],
            "note": "templates; replace <placeholders>. Commands not scoped to one entity are denied."}


def verdict(command):
    cmd = " ".join(command.strip().split())
    best = None
    for t, rx, safety, reason in ledger():
        if rx.match(cmd):
            if "<" not in t:                      # an exact literal entry wins
                return safety, reason
            best = best or (safety, reason)
    return best or ("unknown", "")


def _blocks(text, start_rx):
    out, cur = [], None
    for line in text.splitlines():
        if re.match(start_rx, line):
            cur = [line]
            out.append(cur)
        elif cur is not None:
            cur.append(line)
    return ["\n".join(b) for b in out]


def answer(command, snap, uptime_s):
    """Output for an allowed command from the device's captured FRR state, or None."""
    cmd = " ".join(command.strip().split())
    def get(c):
        r = snap["commands"].get(c) or {}
        return r.get("stdout") or ""

    def failed(c):          # the daemon behind a command is not answering
        r = snap["commands"].get(c) or {}
        return (r.get("stderr") or r.get("stdout") or "").strip() if r.get("rc") else None
    m = re.match(r"show interfaces (\S+)", cmd, re.I)
    if m:
        for b in _blocks(get("show interface"), r"^Interface \S+ is "):
            if re.match(rf"^Interface {re.escape(m.group(1))} is ", b):
                return b
        return f"error: device {m.group(1)} not found"
    m = re.match(r"show isis adjacency (\S+)", cmd, re.I)
    if m:
        if failed("show isis neighbor"):
            return "error: " + failed("show isis neighbor")
        for b in _blocks(get("show isis neighbor detail"), r"^ \S+\s*$|^ ?\S+$"):
            if m.group(1).lower() in b.split("\n")[0].lower():
                return b
        lines = [l for l in get("show isis neighbor").splitlines() if m.group(1).lower() in l.lower()]
        return "\n".join(lines) if lines else "IS-IS instance: no adjacency with that system id"
    m = re.match(r"show bgp neighbor (\S+)", cmd, re.I)
    if m:
        if failed("show bgp neighbors"):
            return "error: " + failed("show bgp neighbors")
        for b in _blocks(get("show bgp neighbors"), r"^BGP neighbor is "):
            if re.match(rf"^BGP neighbor is {re.escape(m.group(1))},", b):
                return b
        return "error: no such BGP neighbor"
    m = re.match(r"show route (\S+)", cmd, re.I)
    if m:
        try:
            dest = ipaddress.ip_network(m.group(1), strict=False)
        except ValueError:
            return "error: invalid destination"
        best, bl = None, []
        blocks, cur = [], None
        for line in get("show ip route").splitlines():
            mm = re.match(r"^\S+\s+(\d+\.\d+\.\d+\.\d+/\d+)", line)
            if mm:
                cur = [ipaddress.ip_network(mm.group(1)), [line]]
                blocks.append(cur)
            elif cur and line.startswith(" "):
                cur[1].append(line)
        for net, lines in blocks:
            if dest.subnet_of(net) and (best is None or net.prefixlen > best.prefixlen):
                best, bl = net, lines
        return "\n".join(bl) if bl else "error: no route to destination"
    m = re.match(r"show ldp (?:neighbor|session) (\S+)", cmd, re.I)
    if m:
        lines = [l for l in get("show mpls ldp neighbor").splitlines() if m.group(1) in l]
        return "\n".join(lines) if lines else "error: no such LDP neighbor"
    if re.match(r"show system uptime$", cmd, re.I):
        return f"System booted: {int(uptime_s // 86400)} days, {int(uptime_s % 86400 // 3600)} hours, {int(uptime_s % 3600 // 60)} minutes ago"
    if re.match(r"show chassis alarms$", cmd, re.I):
        return "No alarms currently active"
    return None


# ---------------------------------------------------------------- record-only routers
def _stamp(ts):
    import datetime
    d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
    return d.strftime("%Y/%m/%d %H:%M:%S.") + f"{d.microsecond // 10000:02d}"


def sim_interface(template, ifn, desc, mtu, ip, up, downs, last_down, last_up, tag):
    """An interface block in the routing software's format, built from a block a running
    router printed (template) with this interface's identity and line history put in."""
    import hashlib
    h = hashlib.blake2b(tag.encode(), digest_size=6).hexdigest()
    mac = "aa:c1:ab:" + ":".join(h[i:i + 2] for i in (0, 2, 4))
    out = []
    for line in template.splitlines():
        if line.startswith("Interface "):
            line = f"Interface {ifn} is up, line protocol is {'up' if up else 'down'}"
        elif "Link ups:" in line:
            line = f"  Link ups:       {downs + 1 if up else downs}    last: {_stamp(last_up) if last_up else '(never)'}"
        elif "Link downs:" in line:
            line = f"  Link downs:     {downs}    last: {_stamp(last_down) if last_down else '(never)'}"
        elif line.strip().startswith("Description:"):
            line = f"  Description: {desc}"
        elif re.match(r"\s+index \d+", line):
            line = re.sub(r"index \d+", f"index {1000 + int(h[:4], 16) % 9000}", line)
            line = re.sub(r"mtu \d+", f"mtu {mtu}", line)
        elif line.strip().startswith("flags:"):
            line = "  flags: <UP,LOWER_UP,BROADCAST,RUNNING,MULTICAST>" if up else "  flags: <UP,BROADCAST,MULTICAST>"
        elif line.strip().startswith("HWaddr:"):
            line = f"  HWaddr: {mac}"
        elif line.strip().startswith("inet6 "):
            m = mac.split(":")
            line = f"  inet6 fe80::a8{m[1]}:{m[2]}ff:fe{m[3]}:{m[4]}{m[5]}/64"
        elif line.strip().startswith("inet "):
            if not ip:
                continue
            line = f"  inet {ip}"
        elif "Parent ifindex" in line:
            line = re.sub(r"\d+", str(2000 + int(h[4:8], 16) % 9000), line)
        out.append(line)
    return "\n".join(out)


def _hms(sec):
    sec = int(sec)
    if sec >= 86400:
        return f"{sec // 86400}d{sec % 86400 // 3600:02d}h{sec % 3600 // 60:02d}m"
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def answer_sim(command, tl, c, now, templates, ifaces):
    """Output of an allowed command on a record-only customer router, from the shared
    timeline. None means no answer (the call times out)."""
    cmd = " ".join(command.strip().split())
    name = c["netbox"]
    if not tl.line_up(name, now):
        return None                                   # its only line is down: unreachable
    downs = [(s, e) for s, e in tl.line.get(name, ()) if s <= now and s >= tl.t0]
    # the running routers' interface and session clocks start when the lab does; record-only ones match that
    from ..sim.timeline import _u
    born = max(tl.t0 - 40 + 20 * _u("born", name), now - tl.uptime(name, now))
    m = re.match(r"show interfaces (\S+)", cmd, re.I)
    if m:
        ifn = m.group(1)
        if ifn not in ifaces or not templates.get("interface"):
            return f"error: device {ifn} not found"
        i = ifaces[ifn]
        if ifn == "eth1":
            return sim_interface(templates["interface"], ifn, i["description"], i["mtu"] or 1500, i.get("ip"), True,
                                 len(downs), downs[-1][0] if downs else None,
                                 downs[-1][1] if downs else born, f"{name}/{ifn}")
        return sim_interface(templates["interface"], ifn, i["description"] or "", i["mtu"] or 1500, i.get("ip"), True, 0,
                             None, born, f"{name}/{ifn}")
    m = re.match(r"show isis adjacency (\S+)", cmd, re.I)
    if m:
        if m.group(1).lower() not in c["pe"].lower() or not tl.igp_up(name, now):
            return "IS-IS instance: no adjacency with that system id"
        return f" {c['pe']:<20}eth1        2  Up            {8 - int(now) % 3:<8} 2020.2020.2020"
    m = re.match(r"show bgp neighbor (\S+)", cmd, re.I)
    if m:
        rr = [(n, ip) for n, ip in tl.reflectors if ip == m.group(1)]
        t = templates.get("bgp", {}).get(m.group(1))
        if not rr or not t:
            return "error: no such BGP neighbor"
        t = t.replace(templates["bgp_local"], c["loopback"]).replace(templates["bgp_name"], name)
        if tl.bgp_up(name, now):
            since = max([e for s, e in tl.bgp.get(name, ()) if e <= now] + [born + 12])
            return re.sub(r"up for \S+", f"up for {_hms(now - since)}", t)
        head = t.split("  BGP state")[0]
        return head + "  BGP state = Active\n  Last read 00:00:%02d, Last write never\n" % (int(now) % 50)
    if re.match(r"show system uptime$", cmd, re.I):
        u = tl.uptime(name, now)
        return f"System booted: {int(u // 86400)} days, {int(u % 86400 // 3600)} hours, {int(u % 3600 // 60)} minutes ago"
    if re.match(r"show chassis alarms$", cmd, re.I):
        return "No alarms currently active"
    return None
