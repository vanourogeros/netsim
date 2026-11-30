# netsim

Emulation oracle N: a containerlab/FRR Clos with collectors, background traffic and ground truth.
The cheap model N̂ will emit the same telemetry schema (`netsim/schema.py`).

## Use

    scripts/install-deps.sh                  # once: docker + containerlab (needs sudo)
    ./lab up                                 # deploy, start collectors and traffic, return
    ./lab up --duration 300 --wait --seed 7  # fixed-length run, then tear down
    ./lab status
    ./lab down                               # finalise ground truth, destroy the lab
    ./lab check [runs/<id>]                  # validate telemetry against the schema

The run controller is detached, so a run survives the shell or SSH session that started it.
One run at a time. `sudo -n` must work for docker and containerlab.

## What a run is

Default scenario `scenarios/clos-2s4l4h.json`: 2 spines, 4 leaves, 4 hosts (10 nodes), eBGP with
ECMP, numbered /31 fabric links, 100 Mbit/s links (netem), MTU 1500. Addressing is in
`netsim/emu/topo.py`.

    runs/<id>/
      ground_truth.json         scenario, seed, topology, placement, faults, timestamps, versions
      ground_truth/traffic.jsonl  every iperf3 flow: 5-tuple, rate, duration, start time
      ground_truth/rib.json     routing tables at convergence
      telemetry/counters.jsonl  per-interface counters from every node, every 5 s
      telemetry/flows.jsonl     1-in-100 sampled flows, softflowd on every router interface (ingress)
      telemetry/syslog.jsonl    FRR and softflowd logs from all routers
      telemetry/probes.jsonl    fping, 1/s, every host to every other host and every loopback
      traffic_results.jsonl     iperf3 outcome per flow (bytes, retransmits, loss)
      lab/                      generated containerlab topology and FRR configs
      run.log, state.json

Collectors listen only on the lab management bridge (192.168.250.1), not on a public address.
The traffic schedule and ECMP hash seeds are a function of (scenario, seed).

## Faults

A scenario's `faults` list schedules faults relative to traffic start (`netsim/emu/faults.py`):

    {"type": "link_loss", "target": "leaf1:eth1", "at_s": 15, "duration_s": 30, "params": {"loss_pct": 10}}

`duration_s: null` keeps the fault until the run ends. Network faults change what the network does;
telemetry faults change only what an observer sees.

| type | target | params | effect |
|---|---|---|---|
| `link_loss` / `link_delay` / `link_rate` | `node:if` | `loss_pct` / `delay_ms`, `jitter_ms` / `rate_mbit` | gray failure on that interface's egress (netem) |
| `link_down` | `node:if` | | interface admin down; peer loses carrier |
| `bgp_session_shutdown` | `node:peer` | | `neighbor shutdown` on node |
| `daemon_freeze` | `node` | `daemon` (bgpd) | SIGSTOP: daemon alive but hung; sessions die at hold timer |
| `route_blackhole` | `node` | `prefix` | kernel blackhole route not visible in BGP |
| `telemetry_silence` | `node` | `streams` | that node's streams stop arriving |
| `counters_freeze` | `node` | | counters keep arriving with stale values |

Ground truth records, per fault, when it was applied and reverted and the commands run (`apply_ok`).
`scenarios/clos-2s4l4h-faultdemo.json` exercises each type once (run `runs/faultdemo2`).
