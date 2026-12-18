"""Register of difficulty dimensions: stated before they are tested.

A dimension is a property of a task that might make it harder for an agent. Each entry
says what it is, how a user can state it for a real incident (the intake question), how
it is set or measured in the testbed, what we expect, and what has been observed.
Experiments may only vary factors that belong to a registered dimension, so nothing is
tested that was not written down first. `python3 -m netsim.exp.dimensions` prints it.

status: untested | one experiment | replicated
"""

DIMENSIONS = {
    "directness": {
        "question": "Which tool, if any, would have shown the nature of the cause outright?",
        "definition": "Whether a source the agent can query states what kind of thing is wrong (not just that something is).",
        "set_by": ["path_on_record", "drops_visible"],
        "measure": "reference steps from the ticket's entity to the decisive evidence; unreachable if no path",
        "expectation": "Without a direct source the agent finds the surrounding facts and stops.",
        "status": "one experiment",
        "observed": "Detour: 0 of 7 with no direct source. Inventory unlocks the size limit, the drop counter unlocks packet loss.",
    },
    "contradiction": {
        "question": "Did anything on record look like evidence against the true cause?",
        "definition": "A record or reading that appears to rule the cause out.",
        "set_by": ["path_on_record"],
        "measure": "share of sessions that cite the record as proof (the family's record pitfall)",
        "expectation": "The agent trusts the record over a reported symptom.",
        "status": "one experiment",
        "observed": "Recorded MTU 1600 cited as proof in 10 of 16 size-limit sessions with the path hidden, 0 of 16 with it on record.",
    },
    "search_candidates": {
        "question": "What did the ticket name (a device, a customer, a service, nothing), and how many things does that leave in scope?",
        "definition": "Entities the ticket does not rule out.",
        "set_by": ["ticket"],
        "measure": "count of in-scope entities given what the ticket names",
        "expectation": "Size alone matters little.",
        "status": "one experiment",
        "observed": "SD-WAN: a large estate hurt only together with a vague ticket. Multipoint: unnamed service lowered completeness, not correctness.",
    },
    "search_lookalikes": {
        "question": "How many other things showed the same kind of symptom at the time?",
        "definition": "In-scope entities with an anomaly matching the ticket's description around pickup.",
        "set_by": ["haystack"],
        "measure": "count of in-scope entities with a matching alarm, state or label",
        "expectation": "Look-alikes, not size, are what make search hard.",
        "status": "one experiment",
        "observed": "SD-WAN: failures with dozens of look-alikes. Multipoint haystack: a wrong service named as shared in 2 of 8.",
    },
    "search_depth": {
        "question": "How many lookups did it take to get from the ticket to the evidence, and across how many systems?",
        "definition": "References to follow from the ticket's entity to the decisive record, and the alternatives at each step.",
        "set_by": ["labels"],
        "measure": "steps in the record graph; systems crossed",
        "expectation": "The agent follows explicit references well, including across systems.",
        "status": "one experiment",
        "observed": "Multipoint: about seven steps across two systems; membership established in 27 of 27.",
    },
    "timing": {
        "question": "Was the fault still present when it was investigated, and did logs and history still cover it?",
        "definition": "Whether current state shows the fault, and whether evidence of it has expired.",
        "set_by": [],
        "measure": "fault active at pickup; age of the newest relevant log line",
        "expectation": "A fault that is over, with expired evidence, is harder than a live one.",
        "status": "untested",
        "observed": "",
    },
    "tool_friction": {
        "question": "Were commands denied, results paged or calls timing out in ways that got in the way?",
        "definition": "Obstacles in the tools themselves, independent of the evidence.",
        "set_by": [],
        "measure": "denied, timed-out and truncated calls per session",
        "expectation": "Little effect.",
        "status": "untested",
        "observed": "No controlled test. Incidentally: 22 refused or timed-out commands across 18 sessions without a failure attributed to them.",
    },
    "hint": {
        "question": "Did the ticket already carry someone's partial finding?",
        "definition": "A work note describing a first test or suspicion.",
        "set_by": ["ticket"],
        "measure": "ticket variant",
        "expectation": "A hint helps only if no record contradicts it.",
        "status": "one experiment",
        "observed": "Size limit: 7 of 8 with hint and path on record, 1 of 8 with the hint alone.",
    },
    "agent_guidance": {
        "question": "Was the agent given working notes that bear on this kind of mistake?",
        "definition": "A treatment of the agent, not a property of the task: generic notes appended to its instructions.",
        "set_by": ["guidance"],
        "measure": "playbook file given or not",
        "expectation": "Written 18 Dec 2026 before running: generic notes on path evidence cut 'record taken as proof' and "
                       "'never raised the mechanism' on the size limit, and help less on packet loss, where the agent "
                       "already suspects loss and puts it in the wrong place.",
        "status": "one experiment",
        "observed": "detour2, matched settings with nothing on record: size limit 1 of 12 without the notes, 8 of 12 with; "
                    "packet loss 4 of 12 both ways, but the notes moved failures around (0 to 3 of 4 with nothing shown, "
                    "4 to 1 of 4 with the drop counter shown, where agents now named an MTU limit instead of loss).",
    },
}


def dimension_of(factor):
    return [d for d, v in DIMENSIONS.items() if factor in v["set_by"]]


if __name__ == "__main__":
    for name, d in DIMENSIONS.items():
        print(f"{name} [{d['status']}]\n  ask: {d['question']}\n  expect: {d['expectation']}"
              + (f"\n  observed: {d['observed']}" if d["observed"] else "") + "\n")
