# netsim: CEGAR-refined network model for troubleshooting agents
Goal: find N̂ (cheap model) with ρ(N(I)) ≈_𝒟 ρ̂(N̂(I)); N = containerlab/FRR emulation (oracle).
Rules:
- Every run writes ground truth (topology, fault, placement, seed, timestamps) next to its telemetry, under runs/<id>/.
- Same schema for emulated and simulated telemetry (counters, flows, syslog, probes, metrics).
- Refinements to N̂ must be general mechanisms, never fitted to one scenario; keep held-out scenarios untouched.
- Don't expose collector ports publicly; don't delete runs/; commit code and small results to git.
Second goal: replicate network incidents that a custom troubleshooting agent failed on, to learn what drives troubleshooting difficulty and how to improve the agent; the CEGAR loop is the means to replay such scenarios cheaply and controllably. A scenario (scenarios/*.json + seed) must therefore fully determine a run.
Emulation: `./lab up|down|status|check` (see README.md); telemetry schema in netsim/schema.py; `python3 tests/check_offline.py` before committing fault or topology changes.
Real reference material (target network, Otto's playbook, ten failed-case traces) is in data/otto/ (git-ignored; index in data/README.md). The target is an SD-WAN/SASE overlay, not a Clos: read network_overview_for_simulation.md before designing scenarios or faults.
