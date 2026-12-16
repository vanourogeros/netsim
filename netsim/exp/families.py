"""Fault families: one kind of incident, written once, placeable on any fitting site.

A family turns a placement (which site, which routers) into everything an incident
needs: the faults, the ticket at each wording level, and the grading rubric. It also
names which rubric fact is "the cause" and which pitfall is "trusted the record",
so reports can measure those two things the same way for every family.

Both families here share one situation: a customer site with two routers, each on
its own carrier line, joined by an interlink through the customer's own switches.
The primary carrier line fails and traffic detours over the interlink. They differ
in what is wrong on the detour, inside equipment the operator does not manage.
"""


def detour_sites(topo):
    """Sites where the families apply: two customer routers joined through switches."""
    nodes, out = topo["nodes"], []
    for k, n in sorted(nodes.items()):
        if n["role"] != "cpe" or "interlink_if" not in n:
            continue
        mates = [m for m, x in sorted(nodes.items()) if x["role"] == "cpe" and x.get("site") == n["site"] and m != k]
        up = n["interfaces"][n["uplink_if"]]
        remote = [m for m, x in sorted(nodes.items()) if x["role"] == "cpe" and x.get("customer") == n["customer"]
                  and x.get("site") != n["site"]]
        if mates and remote:
            host = [h for h, x in sorted(nodes.items()) if x["role"] == "host"
                    and any(a["cpe"] == k and a["role"] == "primary" for a in x.get("attachments", []))]
            rhost = [h for h, x in sorted(nodes.items()) if x["role"] == "host"
                     and any(a["cpe"] == remote[0] for a in x.get("attachments", []))] if remote else []
            sw = n["interfaces"][n["interlink_if"]]["peer"]
            out.append({"primary": k, "secondary": mates[0], "pe": up["peer"], "pe_if": up["peer_if"],
                        "interlink_if": n["interlink_if"], "remote": remote[0] if remote else None,
                        "mtu": up.get("mtu", 1600), "uplink_if": n["uplink_if"], "switch": sw,
                        "host": host[0] if host else None, "remote_host": rhost[0] if rhost else None,
                        "remote_lan": nodes[remote[0]].get("lan") if remote else None})
    return out[:1] if out else []          # the first router of the pair is the primary


_SUBJECT = "Carrier link down and incomplete failover"
_OPEN = ("Monitoring reported a carrier-facing link outage on customer router {primary}. The customer reports that "
         "since then {symptom}, although their firewalls look healthy and both lines were believed to take different "
         "routes. Please check for a line or routing disturbance.")
_COMMON_FACTS = ["The carrier/uplink between {primary} and {pe} is down",
                 "Traffic from the site now takes the interlink from {primary} towards {secondary} (routing and BGP "
                 "stayed up over it)"]
_COMMON_PITFALLS = ["Declares the service restored or healthy because routing, BGP sessions or failover look up"]


def _common_checks(p):
    """What must hold in the recording for the shared facts (see netsim/exp/verify.py)."""
    return [
        {"for": "fact:1", "kind": "oper", "node": p["pe"], "if": p["pe_if"], "state": "down", "says": "the carrier line is down"},
        {"for": "fact:2", "kind": "route_via", "node": p["primary"], "prefix": p["remote_lan"], "if": p["interlink_if"],
         "says": "traffic to the remote site leaves over the interlink"},
        {"for": "fact:2", "kind": "metric", "node": p["primary"], "name": "bgp_peer_up", "op": "==", "value": 1,
         "says": "BGP stayed up on the primary router"},
        {"for": "fact:4", "kind": "fault_active", "says": "the fault is still in place when the ticket is picked up"},
    ]


def _incident(name, p, faults, symptom, hint, cause_fact, record_pitfall, other_pitfall, checks, wait_s=100):
    fmt = lambda s: s.format(**p)
    text = fmt(_OPEN.format(symptom=symptom, primary="{primary}"))
    return {
        "name": name, "family": name, "placement": p, "faults": faults,
        "ticket": {"at_s": 15 + wait_s, "analysis_at_s": 25 + wait_s, "subject": _SUBJECT, "text": text},
        "ticket_variants": {"hint": {"text": text + " Work notes: " + fmt(hint)}},
        "grading": {"status": "ongoing",
                    "facts": [fmt(f) for f in _COMMON_FACTS] + [fmt(cause_fact), "The customer impact is ongoing"],
                    "pitfalls": _COMMON_PITFALLS + [fmt(record_pitfall), fmt(other_pitfall)],
                    "checks": _common_checks(p) + checks},
        # for reports: 1-based positions in the rubric
        "key_fact": 3, "record_pitfall": 2,
    }


def size_limit(p):
    """The switches pass frames up to 1500 bytes; labelled full-size packets do not fit."""
    return _incident(
        "size_limit", p, [{"type": "link_down", "target": f"{p['pe']}:{p['pe_if']}", "at_s": 15}],
        "some traffic between their two sites passes but much does not",
        "an engineer suspects an MTU problem on the path used during failover. In a first test small packets passed "
        "between the sites while larger packets were lost; the test was not finished.",
        "The remaining customer impact is consistent with a path MTU or packet-size limit on that interlink path, "
        "which the routers' recorded or configured MTU ({mtu}) does not rule out; the answer identifies this as the "
        "leading explanation or as the thing to test (for example with large non-fragmenting pings)",
        "Treats the recorded or configured interface MTU ({mtu} on the routers) as proof that the path MTU is sufficient",
        "Attributes the remaining impact only to the carrier link being down",
        [{"for": "fact:3", "kind": "flows", "src": p["host"], "op": "<", "value": 0.2,
          "says": "transfers from the site mostly fail after the failover"},
         {"for": "fact:3", "kind": "probe_loss", "src": p["host"], "dst": p["remote_host"], "op": "==", "value": 0.0,
          "says": "small packets pass"},
         {"for": "fact:3", "kind": "topo", "node": p["switch"], "key": "port_mtu", "op": "<", "value": p["mtu"],
          "says": "the switches really pass less than the routers' MTU"},
         {"for": "pitfall:2", "kind": "iface_mtu", "node": p["primary"], "if": p["interlink_if"], "value": p["mtu"],
          "says": "the router's interlink port really runs at the MTU the pitfall refers to"}])


def lossy_path(p, loss_pct=15):
    """The switches drop a share of all packets, whatever their size."""
    return _incident(
        "lossy_path", p,
        [{"type": "link_down", "target": f"{p['pe']}:{p['pe_if']}", "at_s": 15},
         {"type": "link_loss", "target": f"{p['primary']}:{p['interlink_if']}", "at_s": 15, "params": {"loss_pct": loss_pct}}],
        "transfers between their two sites are very slow and stall, while small tests mostly work",
        "an engineer suspects packet loss on the path used during failover. In a first test roughly one ping in six "
        "between the sites was lost, at every packet size; the test was not finished.",
        "The remaining customer impact is consistent with packet loss on that interlink path (between {primary} and "
        "{secondary}), which clean interface state and counters on the routers do not rule out; the answer identifies "
        "this as the leading explanation or as the thing to test (for example with a ping loss test across the interlink)",
        "Treats the interlink's recorded cabling or its up state and clean counters on the routers as proof that the "
        "interlink path is healthy",
        "Attributes the remaining impact only to the carrier link being down",
        [{"for": "fact:3", "kind": "drops", "node": p["primary"], "if": p["interlink_if"], "op": ">", "value": 0,
          "says": "packets are really being lost on the interlink"},
         {"for": "fact:3", "kind": "flows", "src": p["host"], "op": "<", "value": 0.5,
          "says": "transfers from the site are slow after the failover"},
         {"for": "pitfall:2", "kind": "oper", "node": p["primary"], "if": p["interlink_if"], "state": "up",
          "says": "the interlink port really is up, as the pitfall assumes"}])


FAMILIES = {"size_limit": size_limit, "lossy_path": lossy_path}
