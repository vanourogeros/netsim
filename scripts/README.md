# scripts

Helpers around the lab and the agent harness. Each prints its usage in its header.

## Setup

| Script | What it does |
|---|---|
| `install-deps.sh` | Install Docker and containerlab (needs sudo). Run once. |
| `netbox-up.sh` | Start or reset a stock NetBox on localhost. |
| `clickhouse-up.sh` | Start a stock ClickHouse on localhost for the log store. |

## Running

| Script | What it does |
|---|---|
| `run_agent.sh` | Run one headless agent session on a recorded run, then judge it. Settings via PROFILE, INCIDENT, TICKET, PLAYBOOK. |
| `run_labs.sh` | Record several scenarios one after another. |
| `run_matrix.py` | Older runner for a matrix of runs, tool profiles and playbooks (superseded by netsim.exp.run for experiments). |

## Inspecting a run

| Script | What it does |
|---|---|
| `incident_report.py` | For a multi-incident run: were faults applied and reverted, what the network showed, did it recover. |
| `timing_report.py` | Time and cost of every stage for one or more runs. |
| `runs_index.py` | Regenerate `runs/README.md`, the list of recorded runs. |
| `timeline.py` | Compact timeline of a run: faults, roles, neighbour states. |
| `factor_report.py` | Per-cell table for sessions named by a prefix (superseded by netsim.exp.report). |
| `haystack_report.py` | How quickly agents reached the affected devices in a matrix. |

## Building scenarios

| Script | What it does |
|---|---|
| `make_variants.py` | Derive difficulty variants of an SD-WAN incident scenario. |
| `make_backbone.py` | Write the 44-router variant of a backbone scenario. |

## Checking the simulated layer against the emulated one

| Script | What it does |
|---|---|
| `calibrate_protocols.py` | Measure protocol delays on emulated runs for the simulated layer. |
| `check_sim_consistency.py` | Check that all tools tell one story about simulated routers. |
| `calibrate.py` | Compare what the lab exposes for a replayed SD-WAN incident with the real traces. |
| `estate_scorecard.py` | Compare the simulated SD-WAN estate with the production figures. |
| `find_tells.py` | Look for queries whose answers separate emulated from simulated devices. |
