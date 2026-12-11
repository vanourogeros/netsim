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
