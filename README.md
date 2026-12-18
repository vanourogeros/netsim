# netsim

A testbed for network troubleshooting agents. It answers one question in a repeatable way:
**what makes an incident hard for an agent to diagnose?**

An incident is run once on real routing software in containers and recorded. Agents then
investigate that recording through the same kinds of tools a production agent has (NetBox,
monitoring, logs by SQL, guarded device commands, an optical controller), and a judge grades
each diagnosis. An experiment changes one thing at a time about what the agent can see.

## Start here

Replay a recorded incident with an agent (no lab needed):

    scripts/netbox-up.sh reset && scripts/clickhouse-up.sh        # once: NetBox and ClickHouse on localhost
    python3 -m netsim.netbox.populate runs/binc-b                 # once per network (about 5 min)
    PROFILE=prod,belnet INCIDENT=0 scripts/run_agent.sh runs/binc-b sonnet my-first-session
    cat runs/binc-b/agent/my-first-session/judge.json

Record a new run (needs Docker and containerlab; `scripts/install-deps.sh`):

    ./lab up --scenario scenarios/backbone-incidents.json --wait --run-id my-run
    scripts/incident_report.py runs/my-run

Run a whole experiment and read it:

    python3 -m netsim.exp.plan experiments/detour.json
    python3 -m netsim.exp.run experiments/detour.plan.json runs/bexp-detour1
    python3 -m netsim.exp.report experiments/detour.plan.json
    python3 -m netsim.exp.ledger collect && python3 -m netsim.exp.ledger history

Agent sessions use the `claude` command line and cost roughly $0.15 to $0.75 each.

## Repository map

| Path | What is in it |
|---|---|
| `lab` | Command to bring the emulated network up and down and record a run |
| `netsim/emu/` | The emulated layer: topologies, fault injection, collectors, traffic |
| `netsim/sim/` | The simulated layer: surroundings computed from one event timeline, record-only inventory |
| `netsim/agent/` | The tool layer the agent talks to (MCP server), the facades for monitoring, logs, device commands and the optical controller, and the judge |
| `netsim/netbox/` | Loading and adjusting NetBox |
| `netsim/exp/` | Experiments: fault families, factors, dimension register, generator, runner, report, rubric checks, intake and network checkers, results ledger |
| `netsim/labs/` | Self-contained labs that need no emulation (the multipoint discovery lab) |
| `scenarios/` | Scenario files: a network, faults, ticket and grading criteria. `generated/` is written by the experiment generator |
| `networks/` | Network specifications: `template.json` and one file per network |
| `incidents/` | Incident specifications: `template.json` and filled cases |
| `experiments/` | Experiment files, their plans, session lists and results |
| `results/` | The ledger (one row per judged session), rubric wordings, coded failure modes; older matrix results |
| `runs/` | Recorded runs with their agent sessions; `runs/README.md` lists them |
| `scripts/` | Helpers; `scripts/README.md` lists them |
| `docs/` | Specification guides and the pages published from this work; `docs/README.md` |
| `data/` | Partner material. Only the device-command ledger is in the repository; see `data/README.md` |
| `tests/check_offline.py` | Checks every scenario and the timeline without a lab; run before committing |
| `CLAUDE.md` | Working rules for the coding assistant used on this project |

## How the pieces fit

Three layers sit behind one tool layer, and the agent cannot tell which one answered:

- **Emulated**: real routers in containers, real traffic, a fault injected once. Used for anything
  whose behaviour cannot be predicted by hand. Recorded to `runs/<id>/`.
- **Simulated**: computed answers for devices that are not running, all derived from one event
  timeline so that both ends of a line and all tools agree.
- **Recorded only**: static records in NetBox and the optical controller.

The workflow on top: describe a network and an incident (`networks/`, `incidents/`), place the
case on the registered difficulty dimensions (`python3 -m netsim.exp.dimensions`), generate an
experiment that varies one thing at a time (`experiments/`), run it, and read the ledger.

## Specifications

A case enters the testbed as two files with fixed fields. Any field may be left `null`: the testbed
then uses its default, and that default is something an experiment can vary. Full guides:
`docs/network_description.md` and `docs/incident_intake.md`.

### Network specification (`networks/<name>.json`, from `networks/template.json`)

One per network. Check with `python3 -m netsim.exp.network networks/<name>.json`, which reports what
is given, lists every open field with the difficulty dimension it affects, and verifies that the tool
names match what the tool server offers. Filled examples: `networks/backbone.json`, `networks/sdwan.json`.

| Section | Fields |
|---|---|
| `structure` | `kind`; `roles` (each with `role`, `count`, `emulated`); `sites`; `customers`; `connectivity` |
| `ownership` | `managed_roles`; `unmanaged` (each with `what`, `where`, `visible_in`): equipment that carries traffic but is not the operator's |
| `design` | `routing`; `services`; `redundancy` |
| `tools` | One entry per system the agent can query: `name`, `product`, `backing` (real product or stand-in), `endpoint`, `auth`, `mcp_tools` (exact tool names), `knows`, `does_not_know`, `naming`, `staleness`, `time_behaviour` (cut at ticket time or not), `setting_applied_to` (the data or the answers), `external_agent` (can an agent's own connector be pointed at it), `limits` |
| `access` | How an agent connects: `protocol`, `start_command`, `tool_profile`, `remote_access`, `auth`, `session_isolation`, `call_logging`, `ticket_in`, `answer_out` |
| `background` | A quiet day: `alarms_opened_per_day`, `open_problems`, `chronic_flappers`, `share_down_normally`, `log_lines_per_day`, `history_available` |
| `scale` | `devices_on_record`, `interfaces_on_record`, `part_emulated` |

How an agent reaches the tools today (from the backbone specification): one tool server per session,
speaking MCP over standard input and output, started with
`python3 -m netsim.agent.mcp_server runs/<id> --session <name> --profile prod,belnet --incident <n>`.
NetBox (`127.0.0.1:8085`) and ClickHouse (`127.0.0.1:8123`) are the real products and listen on
localhost only; an agent's own NetBox and SQL connectors can be pointed at them. Monitoring, device
commands and the optical controller are stand-ins inside the tool server. There is no remote
(HTTP) access to the tool server yet.

### Incident specification (`incidents/<name>.json`, from `incidents/template.json`)

One per incident. Check with `python3 -m netsim.exp.intake incidents/<name>.json`, which reports what
is missing and whether the incident can be replayed now, needs a new fault family, or depends on
something the testbed cannot do. Filled example: `incidents/backbone-case01.json`.

| Section | Fields |
|---|---|
| `mechanism` | `what_broke`, `where`, `why_symptom`, `kind` (one of the fault kinds the lab can inject), `confirmed` |
| `topology` | `devices` (each with `name`, `role`, `managed`, `visible_in`); `links` (each with `a`, `b`, `via`); `needs` (anything the testbed does not support yet) |
| `timeline` | `fault_start`, `ticket_raised`, `agent_looked`, `resolved_at`, `fault_present_when_agent_looked` |
| `sources` | What each tool showed at the time: `inventory`, `monitoring`, `logs`, `device_commands`, `optical` |
| `ticket` | `subject`, `text`, `notes_before_agent` |
| `expected` | `right_answer`, `must_state`, `agent_error`, `failing_run_available` |
| `difficulty` | One line per dimension: `direct_source`, `contradicting_record`, `ticket_named`, `in_scope_count`, `lookalikes`, `lookups_and_systems`, `fault_present`, `tool_obstacles`, `prior_hint` |

The format is expected to change as more incidents come in. Each file carries `spec_version`.
Adding an optional field does not change the version: an older file simply leaves it open. Renaming
or removing a field raises the version and needs the older files migrated. The checkers report a
file's version and any field the current template does not know, and the results ledger stores a
fingerprint of the specification files each result came from.

The difficulty dimensions themselves are registered in `netsim/exp/dimensions.py`
(`python3 -m netsim.exp.dimensions` prints them); an experiment may only vary a registered one.

Sections below are reference, in the order the testbed grew: the lab, faults, the agent harness,
the simulated estate, NetBox, replicated incidents, the backbone tool surface, multi-incident
runs, the shared timeline, writing an incident, and experiments.

## The lab

    scripts/install-deps.sh                  # once: docker + containerlab (needs sudo)
    ./lab up                                 # deploy, start collectors and traffic, return
    ./lab up --duration 300 --wait --seed 7  # fixed-length run, then tear down
    ./lab status
    ./lab down                               # finalise ground truth, destroy the lab
    ./lab check [runs/<id>]                  # validate telemetry against the schema

The run controller is detached, so a run survives the shell or SSH session that started it.
One run at a time. `sudo -n` must work for docker and containerlab.

## Topologies

`kind` in the scenario picks the builder:

- `clos` (`scenarios/clos-2s4l4h.json`, `netsim/emu/clos.py`): 2 spines, 4 leaves, 4 hosts, eBGP with ECMP.
- `sdwan` (`scenarios/sdwan-4site.json`, `netsim/emu/sdwan.py`): modelled on the production estate in
  `data/otto/network_overview_for_simulation.md`. Sites have one gateway or an HA pair (`<site>-1` primary,
  `<site>-2` secondary, VRRP via keepalived on the LAN); each gateway has its own ISP line(s) to an `inet`
  node; GRE tunnels per VPN partition (hub-and-spoke or mesh) carry OSPF, and only the HA master forms
  adjacencies (the standby's tunnels stay up but passive). A provisioned-but-inactive line gives
  permanently down tunnels as background. 12 nodes: 7 gateways, `inet`, 4 site hosts.

Every node's setup is a generated `/etc/netsim/boot.sh` (from `runs/<id>/lab/config/<node>/`), so a
power-cycled node comes back the way a real one would.

## What a run is

    runs/<id>/
      ground_truth.json         scenario (incl. ticket), seed, topology (sites, tunnels, lines), placement,
                                faults with apply/revert times, timestamps, versions
      ground_truth/traffic.jsonl  every iperf3 flow: 5-tuple, rate, duration, start time
      ground_truth/rib.json     routing tables at convergence
      telemetry/counters.jsonl  per-interface counters (incl. tunnels) from every node, every 5 s
      telemetry/metrics.jsonl   device metrics every 5 s: daemon_up, ha_state, ospf_neighbor, bgp_peer_up,
                                route_total{proto,table=rib|fib}, kernel_route_total, tunnel_status/loss/rtt,
                                line_probe_up/rtt (names in netsim/schema.py)
      telemetry/flows.jsonl     1-in-100 sampled flows, softflowd on every router link interface (ingress)
      telemetry/syslog.jsonl    FRR, keepalived and softflowd logs from all routers
      telemetry/probes.jsonl    fping, 1/s, every host to every other host
      traffic_results.jsonl     iperf3 outcome per flow (bytes, retransmits, loss)
      lab/                      generated containerlab topology and node configs
      run.log, state.json

Collectors listen only on the lab management bridge (192.168.250.1), not on a public address.
The traffic schedule and ECMP hash seeds are a function of (scenario, seed).

    scripts/timeline.py runs/<id> [node ...]   # faults, HA roles, OSPF states, RIB/FIB, probe loss per 10 s
    python3 tests/check_offline.py             # all scenarios build; every fault yields commands

## Faults

A scenario's `faults` list schedules faults relative to traffic start (`netsim/emu/faults.py`):

    {"type": "link_loss", "target": "leaf1:eth1", "at_s": 15, "duration_s": 30, "params": {"loss_pct": 10}}

`duration_s: null` keeps the fault until the run ends. Network faults change what the network does;
telemetry faults change only what an observer sees.

| type | target | params | effect |
|---|---|---|---|
| `link_loss` / `link_delay` / `link_rate` | `node:if` | `loss_pct` / `delay_ms`, `jitter_ms` / `rate_mbit` | gray failure on that interface's egress (netem) |
| `link_down` | `node:if` | | interface admin down; peer loses carrier |
| `proto_drop` | `node:if` (incl. tunnels) | `what`: `ospf_dbd`, `ospf_hello`, `ospf_lsu`, `ospf_all`, `bgp`, `icmp` | ingress drop of one kind of control packet; any fault takes `staged: true` to apply only at the node's next boot |
| `if_mtu` | `node:if` (incl. tunnels) | `mtu`, `persist`, `staged` | MTU change; `staged` only edits the boot config, so it bites at the next reboot |
| `node_down` | `node` | | power off (daemons stop, tunnels vanish, links down, telemetry silent); revert = power on and boot |
| `daemon_kill` | `node` | `daemon` | daemon dies and watchfrr does not restart it (`vtysh`: "ospfd is not running") |
| `fib_install_block` | `node` | `proto`, `route_map` | zebra keeps the routes in the RIB, installs none in the FIB |
| `bgp_session_shutdown` | `node:peer` | | `neighbor shutdown` on node |
| `daemon_freeze` | `node` | `daemon` (bgpd) | SIGSTOP: daemon alive but hung; sessions die at hold timer |
| `route_blackhole` | `node` | `prefix` | kernel blackhole route not visible in BGP |
| `telemetry_silence` | `node` | `streams` | that node's streams stop arriving |
| `counters_freeze` | `node` | | counters keep arriving with stale values |

Ground truth records, per fault, when it was applied and reverted and the commands run (`apply_ok`).
`scenarios/clos-2s4l4h-faultdemo.json` exercises the Clos-applicable types once (run `runs/faultdemo4`).

## Troubleshooting agents

An agent works on a finished run as the network looked at the scenario's analysis time
(`ticket.analysis_at_s`): telemetry is cut off there, and read-only `vtysh` output is served from the
snapshot the controller captured at that moment (`runs/<id>/snapshots/analysis/`). Replays are
deterministic and cheap, and a simulator can serve the same interface. Nothing exposes ground truth.

    python3 -m netsim.agent.mcp_server runs/<id>                       # MCP server (stdio), 16 tools
    python3 -m netsim.agent.mcp_server runs/<id> --call TOOL '{json}'  # one call, for testing
    scripts/run_agent.sh runs/<id> [MODEL] [SESSION]                   # headless Claude Code agent + grade
    python3 -m netsim.agent.grade runs/<id> [SESSION] [--rubric scenarios/X.json]

Tools (`netsim/agent/tools.py`): ticket and time; inventory (devices with HA role from config, IP owner,
interfaces/tunnels, ISP lines, intended config); metrics, interface counters, logs, sampled flows,
probes; `list_vtysh_commands` / `run_vtysh_command`; `submit_diagnosis` (status, causes as
device + category, summary, actions). Results are capped and report truncation.
Each session writes `runs/<id>/agent/<session>/`: `calls.jsonl` (every tool call), `transcript.jsonl`,
`diagnosis.json`, `final_answer.md`, `grade.json`. The agent runs from an empty directory so no
project file is in its context.

Grading (`scenario.grading`): expected status, expected causes (device + category credits), and
pitfalls a good answer must avoid (listed for a judge, not scored yet).

| run | agent | score | calls | cost | notes |
|---|---|---|---|---|---|
| `case01-d` | Sonnet (`sonnet-1`) | 1.0 | 36 | $0.45 | found the MTU mismatch from the ospfd log; said the standby peers having no adjacency is expected |
| `case03-b` | Sonnet (`sonnet-1`) | 1.0 | 35 | $0.61 | found reboots, dead ospfd on aab-2 and the FIB filter on aab-1; status ongoing |

## Difficulty knobs

Agent side (no new lab run; `PROFILE=` for `scripts/run_agent.sh`, `--profile` for the server):
`otto` returns OSPF neighbours as Otto's tool does (bare router id, numeric state code, no peer
hostname); `no_cli` removes live device access. `PLAYBOOK=` appends a playbook to the agent prompt.

Scenario side (`scripts/make_variants.py scenarios/X.json` writes `X-noise` and `X-scale-noise`):
`background` (netsim/emu/background.py) expands, from the seed, into faults marked
`"background": true` that graders ignore: standby tunnels down, flapping and lossy standby ISP lines,
unrelated daemon log chatter. Only HA-standby ends are touched, never the incident's sites, so
reachability is unchanged. Scale adds sites as new partitions after the existing ones, so the
incident's tunnel ids and fault targets stay valid.

`scripts/run_matrix.py results/matrix1.json` runs agents over (run x profile x playbook) cells with
repeats, resumable and budget-capped, and writes `results/matrix1.summary.md`.

## Sim-to-real checks

A replay is only useful if the agent sees what the real agent saw, no more and no less.

- `PROFILE=prod` (= `otto` + `no_probes` + `freeform`): neighbour metrics as bare router ids and numeric
  states, no site-to-site probes (production has none), and a free-text diagnosis instead of a category
  list (the list was a hint). Free-text answers are scored by `python3 -m netsim.agent.judge RUN SESSION`
  against `grading.facts` and `grading.pitfalls` (LLM judge; pitfalls cost 0.25 each).
- `scripts/calibrate.py scenarios/calibration/case01.json runs/<id>` compares, item by item, the evidence
  in Otto's real trace with what our tools return: EXTRA = a shortcut we offer, MISSING = realism we lack.
- Gateways log like production (`logging.frr_level`, default `errors`; no adjacency-change lines), so
  routing state is visible only as metrics. Config is served as of analysis time. Log noise varies per
  line and mixes severities.
- Case 01 is now a staged `proto_drop` of OSPF database-description packets: the adjacency sticks in
  ExStart after the reboot and nothing states why, as in the real incident (cause never established).
- An audit of the first 60 sessions (rich profile, MTU variant) showed the answer was in a log line by
  tool call 4-7 in every session; those 42/42 results measure the replay's shortcuts, not the agent.

## Simulated estate (first piece of N-hat)

`netsim/sim/estate.py` is a seeded, query-driven model of what is not emulated: hundreds of other
sites, days of history, and telemetry layers the lab lacks (IPsec SA state, host CPU/memory,
path-selection link state). Nothing is stored; every value is a function of (seed, device, series,
time) computed when a tool asks, so the same query always returns the same data.
`netsim/sim/hybrid.py` splices it with an emulated run behind the same tools:

    PROFILE=prod,no_cli,estate scripts/run_agent.sh runs/<id>      # 300 simulated sites, 7 days
    PROFILE=prod,estate:600 ...                                     # other sizes

Simulated sites sit in other regions with their own hubs, so emulated device state stays true.
Background rates are set from the production overview (now: 7.1% of tunnel ends down, 0.5% slow,
0.25% of adjacencies not Full; targets 9.5%, 0.75%, 0.2%). For emulated gateways the extra layers
are derived from real telemetry so they cannot contradict it. With the estate on, `list_metrics`
holds a 6,400-name catalogue (searchable with `contains`), and logs and flows are newest first.

`scripts/find_tells.py runs/<id>` checks that no estate-wide query separates emulated from simulated
devices (every metric, every log program, flows): currently 0 tells in 144 queries. With
`--session NAME` it replays an agent session and marks the call that first isolated the incident site.
Known tell left: simulated devices refuse live commands. Not checked: value distributions and
sampling cadence.

Production-like profile details from calibrating case 03: no per-daemon liveness metric (daemon state
is seen on the device), `system_uptime_s` shows reboots.

## NetBox as the source of truth

    scripts/netbox-up.sh [reset]                    # stock NetBox + postgres + redis on 127.0.0.1:8085
    python3 -m netsim.netbox.populate runs/<id>     # sites, devices, interfaces (recorded MTU), addresses, prefixes
    PROFILE=prod,estate,netbox scripts/run_agent.sh runs/<id>

With profile `netbox` the agent's inventory tools are replaced by `netbox_get`, a read-only query of
the real NetBox REST API (its own filters and pagination). Emulated and simulated devices are loaded
alike; faults never update NetBox, so its records can be stale (e.g. recorded MTU 1500 on an
interface running at 1400). Loading the big topology with the simulated surroundings (469 devices,
30,306 interfaces) takes about 20 minutes, once per topology. Credentials are generated into
`.netbox.env` (git-ignored). Not yet done: customer-specific customisations (custom filters, plugins),
and a Zabbix-compatible front end for the time series.

Injection giveaways removed: a killed daemon's restarts crash (watchfrr logs "Failed to start"), and
the FIB block is a plausibly named route-map that is also in the intended config.

## Replicated incidents

Scenarios that replay a real incident carry `replicates` (source and mechanism) and `ticket` (what the
troubleshooting agent is given, and when). They are compositions of the general faults above.

| scenario | Otto case | run | what the telemetry shows |
|---|---|---|---|
| `sdwan-case01-ha-exstart` | 01 Four Peers, Two Pairs | `runs/case01-d` | staged tunnel-MTU change; after a power outage the active gateway's adjacencies stick in ExStart/Exchange while its standby and the peer standbys have none; the site is unreachable |
| `sdwan-case03-ha-restored-routing-dead` | 03 HA Restored, Routing Dead | `runs/case03-b` | three primary reboots with failover and failback; at the end HA looks healthy but ospfd is dead on the secondary and the primary has 21 OSPF routes in the RIB, 0 in the FIB; the site is cut off |

## Research backbone and the production tool surface

Topology kind `backbone` (IS-IS, LDP, iBGP with route reflectors, customer routers, customer
switches the operator cannot see). `scenarios/backbone-small.json` is 17 nodes;
`scripts/make_backbone.py <scenario>` writes a 44-router variant.

    scripts/netbox-up.sh reset                      # stock NetBox on 127.0.0.1:8085
    scripts/clickhouse-up.sh                        # ClickHouse on 127.0.0.1:8123 (log store)
    python3 -m netsim.netbox.populate runs/<id>     # emulated routers plus record-only inventory (about 5 min)
    PROFILE=prod,belnet scripts/run_agent.sh runs/<id> sonnet <session-name>

Profile `belnet` gives the agent only: the ticket, NetBox (community MCP server behaviour: full
records unless fields are chosen, pages of 5), a Zabbix-format view (`zabbix_*`), logs by SQL
(`netfabric_sql_*`), device commands that are searched and then run behind an allow/deny guard
(`device_*`), and an optical controller mock (`ciena_*`). NetBox and ClickHouse are the real products;
the Zabbix view and the optical controller are facades over lab data.

The device-command guard reads the partner's command ledger, `data/belnet/overview/cli_commands.jsonl`
(17,490 command templates marked allow or deny), which is in the repository. The rest of the partner
material (network overview, fixtures, traces) is git-ignored.

## Several incidents on one network

A scenario may carry `incidents`: a list of faults with their own ticket and grading rubric. They run
back to back on one lab; each gets a time window, a snapshot of device state when its ticket is picked
up, and a recovery gap. `scenarios/backbone-incidents.json` holds six (17.5 min of lab time).

    ./lab up --scenario scenarios/backbone-incidents.json --wait --run-id <id>
    scripts/incident_report.py runs/<id>            # per incident: faults applied and reverted, recovery
    PROFILE=prod,belnet INCIDENT=2 scripts/run_agent.sh runs/<id> sonnet <session-name>
    PROFILE=prod,belnet INCIDENT=0 TICKET=hint scripts/run_agent.sh runs/<id> sonnet <session-name>

Agent sessions replay from the run's files; the lab is only needed to record. `runs/binc-b` is a
recorded six-incident run with its sessions.

## Record-only surroundings and the shared timeline

Around a backbone run the inventory holds several hundred devices that are not running
(`netsim/sim/inventory.py`). For the managed customer routers among them, one seeded list of events
(`netsim/sim/timeline.py`: line outages, flaps, restarts, BGP resets, line errors, long-standing
backlog) drives every tool answer: monitoring on both ends of the line, the reflectors' BGP sessions,
log lines, device command output. Protocols are not simulated; sessions follow the line by rules whose
delays are measured on the emulation:

    ./lab up --scenario scenarios/calibration/backbone-protocol-delays.json --duration 620 --wait --run-id <id>
    scripts/calibrate_protocols.py runs/<id> --write       # netsim/sim/protocol_delays.json
    scripts/check_sim_consistency.py runs/<id> --incident 5 --netbox   # do the tools tell one story?

Rates are scenario settings under `sim` (`events_per_hour`, `flappers`, `flap_gap_s`). The events of a
run are written to `runs/<id>/ground_truth/sim_timeline.json` and given to the judge as background.

## Writing your own incident

1. Copy an incident from `scenarios/backbone-incidents.json` (or a whole scenario file).
2. Set `faults`: type, target (`node` or `node:interface`), `at_s`, optional `duration_s` and `params`.
   The fault types are in the table under "Faults"; `python3 tests/check_offline.py` validates targets.
   Interface names depend on the topology: print them with
   `python3 -c "import json;from netsim.emu import topo as T;[print(k,v['interfaces'].keys()) for k,v in T.build(json.load(open('scenarios/backbone-small.json')))['nodes'].items()]"`.
3. Write the `ticket` (`subject`, `text`, `at_s` when it is raised, `analysis_at_s` when the agent picks
   it up) and optional `ticket_variants`. Tickets are plain text; nothing generates them.
4. Write `grading`: `status` (`ongoing` or `resolved`), `facts` the answer must state, `pitfalls` it must
   not commit. Check the facts against the recorded state before trusting scores
   (`runs/<id>/snapshots/incident-N/`): one of the first six rubrics was wrong.
5. Record, check, run agents, judge:
   `./lab up ... --wait`, `scripts/incident_report.py`, `scripts/run_agent.sh` (judges automatically),
   `scripts/timing_report.py runs/<id>` for time and cost.

## Experiments: what makes an incident hard

`netsim/exp/` turns "try a variant and see" into a fixed procedure. A task is described by the same
fields every time; an experiment crosses chosen values of those fields and reports the effect of each.

**A task** = network x fault family x factor levels x agent. Everything else is derived.

| Component | File | Input | Output |
|---|---|---|---|
| Fault family | `netsim/exp/families.py` | a placement (site, routers) on a network | faults, ticket at each wording level, grading rubric, which fact is "the cause" and which pitfall is "trusted the record" |
| Factor | `netsim/exp/factors.py` | a level (e.g. path on record: yes/no) | one change to what the agent is given, applied at session start on the same recording |
| Generator | `python3 -m netsim.exp.plan experiments/<name>.json` | the experiment spec | `scenarios/generated/<name>.json` (one incident per family) and `experiments/<name>.plan.json` (every cell) |
| Recorder | `./lab up --scenario scenarios/generated/<name>.json --wait --run-id <id>` | the generated scenario | `runs/<id>/`: telemetry, snapshots, ground truth |
| Runner | `python3 -m netsim.exp.run experiments/<name>.plan.json runs/<id>` | plan, recorded run, NetBox loaded for it | one judged agent session per cell and replicate; resumable |
| Report | `python3 -m netsim.exp.report experiments/<name>.plan.json` | plan and sessions | per cell: fully right, named the cause, trusted the record, calls, cost; per factor level: share fully right with a 95% interval; `experiments/<name>.results.json` |

The spec (`experiments/detour.json` is the first) holds: `base` network, `families`, `factors` with the
levels to cross, `sessions_per_cell`, `agent` (model, tool profile), the `hypothesis` stated before
running, and optionally `adopt` (earlier sessions that belong to a cell).

Factors today (all switch on the same recording, so cells differ in exactly one thing):

| Factor | Levels | What changes |
|---|---|---|
| `path_on_record` | no / yes | NetBox shows one cable between the operator's routers, or the customer switches in between with their port MTU (`netsim.netbox.reveal`) |
| `drops_visible` | no / yes | packets dropped inside the customer's equipment are absent from monitoring, or counted as outbound discards on the sending router (profile `show_drops`) |
| `ticket` | plain / hint | symptom only, or with an engineer's work note describing a first test |

Fault families today: `size_limit` (the detour passes only frames up to 1500 bytes) and `lossy_path`
(the detour drops a share of all packets). Both happen inside equipment the operator does not manage,
after a carrier failure moves traffic onto the detour.

To add a family: write a function in `families.py` that returns faults, ticket texts and rubric for a
placement. To add a factor: add an entry in `factors.py`; if it cannot be applied at session start it
is not a factor but part of a family (it needs its own recording).

### Checking a rubric against the recording

    python3 -m netsim.exp.verify runs/<id> [--incident N]

Rubrics carry `checks`: predicates over the recording at ticket time (interface state, a metric's last
value, the route in use, running MTU, drops, delivered share of transfers, probe loss, whether the fault
is still in place), each tied to a fact, a pitfall's premise or the status. The runner evaluates them
first and refuses to grade agents against a rubric that does not hold. A fact with no check must give a
reason under `unchecked`. Fault families generate their checks; the six hand-written incidents have them too.

### Taking in a real incident

`docs/incident_intake.md` lists what is needed to replay a real incident (mechanism, topology,
timeline, what each source showed, the ticket, the right answer and the agent's error);
`incidents/template.json` is the form and `incidents/backbone-case01.json` a filled example.
`python3 -m netsim.exp.intake incidents/<name>.json` reports what is missing and whether the incident
is replayable now, needs a new fault family, or is blocked on something the testbed cannot do.
