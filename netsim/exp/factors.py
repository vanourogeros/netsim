"""Difficulty factors: named switches that change one thing about a task and nothing else.

Every factor here is applied when a session starts, on an already recorded incident,
so two cells that differ in one factor see the same network, fault and moment.
`kind` says where the switch lives:
  profile   a tool-profile flag passed to the agent's tools
  ticket    which wording of the ticket the agent gets
  inventory a change to what NetBox holds (shared state: cells are run in groups)
A factor that changed what the lab does would need a new recording and belongs in a
fault family, not here.
"""

FACTORS = {
    # Is the path through the customer's switches on record? Off: one cable between our two routers.
    "path_on_record": {"kind": "inventory", "levels": [False, True], "short": "rec", "dimension": "directness",
                       "meaning": "NetBox shows the customer switches (and their port MTU) on the interlink"},
    # Do packets dropped inside the customer's equipment show on our sending router's counters?
    "drops_visible": {"kind": "profile", "levels": [False, True], "short": "drp", "flag": "show_drops", "dimension": "directness",
                      "meaning": "Monitoring counts drops on the interlink as outbound discards on our router"},
    # Does the ticket carry an engineer's note with the symptom pattern?
    "ticket": {"kind": "ticket", "levels": ["plain", "hint"], "short": "", "dimension": "hint",
               "meaning": "Ticket wording: symptom only, or with a work note describing a first test"},
}


def cell_id(family, levels):
    """Stable, readable id of one cell, e.g. size_limit.rec1.drp0.hint"""
    parts = [family]
    for name in sorted(levels, key=lambda n: list(FACTORS).index(n)):
        f, v = FACTORS[name], levels[name]
        parts.append(f"{f['short']}{int(v)}" if isinstance(v, bool) else str(v))
    return ".".join(parts)
