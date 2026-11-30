# data/

`otto/` holds real (anonymized) material about the production troubleshooting agent "Otto" and the
network it works on. It is git-ignored: it is operational data, so committing it is a deliberate choice.

| File | What it is |
|---|---|
| `otto/network_overview_for_simulation.md` | The production network (managed SD-WAN/SASE: HA gateway pairs, IPsec/GRE overlay, OSPF/BGP on FRR, zone firewall), its healthy background state, Otto's tool surface, and what each failed case needs from a simulator |
| `otto/10_wan_ticket_analysis_2.md` | Otto's WAN ticket playbook (prompt): parsing, investigation protocol, anti-patterns, output format |
| `otto/otto_reasoning_errors_anonymized_4.pdf` | Deck "What we measured, and what we found": Otto's reasoning errors over ten cases |
| `otto/otto_traces_anonymized_2.zip` | The ten cases' full traces; extracted under `otto/traces/` (ticket, trace, final answer per case) |

`related/frr_scenario_corpus_note.md`: a colleague's FRR scenario corpus and agent results (93% solved; failures attributed to environment and access, not reasoning).
