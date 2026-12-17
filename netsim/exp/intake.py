"""Check a filled incident intake (docs/incident_intake.md) and say whether it can be replayed.

  python3 -m netsim.exp.intake incidents/<name>.json

Input   one intake file
Output  per section: complete, or what is missing; then a verdict:
          replayable now            the mechanism maps to a fault the lab can inject
          needs a new fault family  supported fault kind, no family written for it yet
          blocked                   depends on something the testbed cannot do yet
          not enough information    no mechanism, or no ticket, or no right answer
"""
import json
import sys

KINDS = {"link_down", "packet_loss", "delay", "rate_limit", "mtu_change", "path_size_limit", "protocol_drop",
         "bgp_session_down", "process_dead", "process_frozen", "blackhole_route", "route_filter", "node_restart",
         "telemetry_gap", "stale_inventory"}
HAVE_FAMILY = {"path_size_limit": "size_limit", "packet_loss": "lossy_path"}
UNSUPPORTED = {"aggregate": "bundles and their members are not emulated",
               "optical_fault": "the optical controller is a mock without faults of its own",
               "vendor_cli": "routers print the lab software's output format",
               "ticket_journal": "tickets are a single text, not a multi-party history",
               "third_party_escalation": "no model of carriers or customers answering"}
REQUIRED = {
    "mechanism": ["what_broke", "where", "why_symptom", "kind", "confirmed"],
    "timeline": ["fault_start", "ticket_raised", "agent_looked", "fault_present_when_agent_looked"],
    "sources": ["inventory", "monitoring", "logs", "device_commands"],
    "ticket": ["subject", "text"],
    "expected": ["right_answer", "agent_error", "failing_run_available"],
    "difficulty": ["direct_source", "contradicting_record", "ticket_named", "in_scope_count", "lookalikes",
                   "lookups_and_systems", "fault_present", "prior_hint"],
}


def check(d):
    missing = {sec: [k for k in keys if d.get(sec, {}).get(k) in (None, "", [])] for sec, keys in REQUIRED.items()}
    topo = d.get("topology", {})
    devs = [x for x in topo.get("devices", []) if x.get("name")]
    missing["topology"] = (["devices"] if not devs else []) + (["links"] if not [l for l in topo.get("links", []) if l.get("a")] else [])
    if not d.get("expected", {}).get("must_state"):
        missing["expected"].append("must_state")
    notes = []
    mech = d.get("mechanism", {})
    blocked = [f"{n}: {UNSUPPORTED[n]}" for n in topo.get("needs", []) if n in UNSUPPORTED]
    if mech.get("kind") in (None, "") or not mech.get("what_broke"):
        verdict = "not enough information: no mechanism. Symptoms alone can only be replayed with a guessed cause."
    elif missing["ticket"] or not d.get("expected", {}).get("right_answer"):
        verdict = "not enough information: the ticket text and the right answer are both needed."
    elif blocked:
        verdict = "blocked: " + "; ".join(blocked)
    elif mech["kind"] not in KINDS:
        verdict = f"needs a new fault type in the lab: kind '{mech['kind']}' is not one the lab injects"
    elif mech["kind"] in HAVE_FAMILY:
        verdict = f"replayable now with fault family '{HAVE_FAMILY[mech['kind']]}'"
    else:
        verdict = f"needs a new fault family: the lab can inject '{mech['kind']}', but no family (ticket and rubric templates) exists for it"
    if mech.get("confirmed") is False:
        notes.append("the cause was not verified; the replay tests the leading explanation, and the rubric should credit naming it as unverified")
    if d.get("expected", {}).get("failing_run_available") is False:
        notes.append("the failing run's trace is not available; we can compare outcomes, not the steps where the agent went wrong")
    if d.get("timeline", {}).get("fault_present_when_agent_looked") is False:
        notes.append("the fault was over when the agent looked; replay with the ticket picked up after the repair")
    if d.get("ticket", {}).get("notes_before_agent"):
        notes.append("the ticket carried work notes; replay with and without them (ticket factor)")
    hidden = [x["name"] for x in devs if not x.get("managed", True) and not x.get("visible_in")]
    if hidden:
        notes.append(f"equipment invisible to every tool: {', '.join(hidden)} (path-on-record factor applies)")
    return missing, verdict, notes


def main(path):
    d = json.load(open(path))
    missing, verdict, notes = check(d)
    print(f"{d.get('id') or path}")
    for sec in ("mechanism", "topology", "timeline", "sources", "ticket", "expected", "difficulty"):
        m = missing.get(sec, [])
        print(f"  {sec:<10} {'complete' if not m else 'missing: ' + ', '.join(m)}")
    print(f"  verdict    {verdict}")
    for n in notes:
        print(f"  note       {n}")


if __name__ == "__main__":
    main(sys.argv[1])
