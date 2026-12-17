# Incident intake: what we need to replay a real incident

One file per incident, copied from `incidents/template.json`. Check it with

    python3 -m netsim.exp.intake incidents/<name>.json

which reports what is missing and whether the testbed can replay the incident today.
Paraphrase freely and replace names; exact values matter only where they are the cause
(an MTU, a speed, a timer). "Unknown" is a valid answer and is better than a guess:
write `null`.

## 1. Mechanism: what actually broke

- `what_broke`: the fault in one sentence, as an engineer would say it afterwards.
- `where`: on which device or link, and whose equipment that is (yours, the customer's, a carrier's).
- `why_symptom`: how that fault produced what the customer saw.
- `kind`: the closest of the kinds listed below, or `other`.
- `confirmed`: was the cause verified, or is it the leading explanation?

This is the section most often missing. Without a mechanism we can replay the symptoms
only if we guess a cause, and then the "right answer" is our guess.

## 2. Topology around it

- `devices`: every device that mattered, with its role, whether you manage it, and in
  which tools it is visible (`inventory`, `monitoring`, `cli`, `logs`, `optical`).
  Devices that mattered but were invisible are the important ones.
- `links`: which devices are connected, and through what (direct, carrier line, customer switches).
- `needs`: anything from the "not supported yet" list below that the incident depends on.

## 3. Timeline

- `fault_start`, `ticket_raised`, `agent_looked`, `resolved_at`: clock times or offsets.
- `fault_present_when_agent_looked`: was the problem still happening when the agent investigated?

## 4. What each source showed when the agent looked

- `inventory`: what it said about the devices and links involved, and anything stale or wrong.
- `monitoring`: alarms that fired, and signals you would have expected but that were absent.
- `logs`: relevant lines, and whether logs covered the period.
- `device_commands`: what the relevant commands returned, or that they were denied or timed out.
- `optical`: what the optical controller showed, if involved.

## 5. The ticket as the agent received it

- `subject`, `text`, and `notes_before_agent`: any work notes already on the ticket.
  Notes matter: a hint in the ticket changes the task.

## 6. The right answer, and what the agent got wrong

- `right_answer`: what a good diagnosis says.
- `must_state`: the two to four statements a correct answer has to contain.
- `agent_error`: where the agent went wrong, in one or two sentences.
- `failing_run_available`: do we have the trace of the run that failed (not a later rerun)?

## 7. Difficulty: where this incident sits on the dimensions we test

One line each; `null` if unknown. These are the questions of the dimension register
(`python3 -m netsim.exp.dimensions`).

- `direct_source`: which tool, if any, would have shown the nature of the cause outright?
- `contradicting_record`: did anything on record look like evidence against the true cause?
- `ticket_named`: what did the ticket name: a device, a customer, a service, nothing?
- `in_scope_count`: roughly how many devices, links or services does that leave in scope?
- `lookalikes`: how many other things showed the same kind of symptom at the time?
- `lookups_and_systems`: how many lookups from the ticket to the evidence, across which systems?
- `fault_present`: was it still happening when investigated?
- `tool_obstacles`: denied commands, missing history, timeouts that got in the way.
- `prior_hint`: did the ticket already carry someone's partial finding?

## What the testbed can reproduce today

Fault kinds (`mechanism.kind`): `link_down`, `packet_loss`, `delay`, `rate_limit`, `mtu_change`
(on a managed port), `path_size_limit` (inside unmanaged equipment), `protocol_drop`,
`bgp_session_down`, `process_dead`, `process_frozen`, `blackhole_route`, `route_filter`,
`node_restart`, `telemetry_gap`, `stale_inventory`.

Not supported yet (`topology.needs`): `aggregate` (bundles and their members), `optical_fault`
(a fault inside the optical layer), `vendor_cli` (output in the real vendor's format),
`ticket_journal` (a long multi-party ticket history), `third_party_escalation`.
