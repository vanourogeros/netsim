# runs

Recorded runs. Each directory holds the ground truth (`ground_truth.json`), the lab files, device snapshots at ticket
time, telemetry, and under `agent/` one directory per agent session (tool calls, transcript, diagnosis, judgement).
Telemetry of the largest runs is not in the repository; those need re-recording before agents can replay them.

Start with `binc-b` (six incidents on the 17-node backbone) and `bexp-detour1` (the detour experiment).

| Run | Scenario | Nodes | Incidents or faults | Judged sessions | Telemetry in repo | Used by experiment |
|---|---|---|---|---|---|---|
| `bcal-proto1` | backbone-protocol-delays | 17 | link_down; link_down; link_down; node_down; link_down; link_ | 0 | yes |  |
| `bcase01-44a` | backbone-case01-failover-mtu-44 | 93 | Belnet Otto case 01 (carrier loss and suspected path MTU issue during failover) | 8 | no |  |
| `bcase01-44b` | backbone-case01-failover-mtu-44 | 93 | Belnet Otto case 01 (carrier loss and suspected path MTU issue during failover) | 8 | no |  |
| `bcase01-a` | backbone-case01-failover-mtu | 17 | Belnet Otto case 01 (carrier loss and suspected path MTU issue during failover) | 0 | yes |  |
| `bcase01-b` | backbone-case01-failover-mtu | 17 | Belnet Otto case 01 (carrier loss and suspected path MTU issue during failover) | 8 | yes |  |
| `bcase01-c` | backbone-case01-failover-mtu | 17 | Belnet Otto case 01 (carrier loss and suspected path MTU issue during failover) | 8 | yes |  |
| `bexp-detour1` | exp-detour | 17 | size_limit, lossy_path | 24 | yes | detour |
| `bh-big2` | sdwan-hub-blackhole-big | 78 | constructed | 6 | no |  |
| `binc-b` | backbone-incidents | 17 | failover-mtu, access-mtu-change, cpe-blackhole, core-link-loss, cpe-bgp-dead, pe-power-cyc | 64 | yes | detour |
| `bmulti-h0` | multipoint-discovery | 0 | shared, decoy_alarm | 8 | no | multipoint |
| `bmulti-h1` | multipoint-discovery | 0 | shared, decoy_alarm | 12 | no | multipoint |
| `bmulti1` | multipoint-discovery | 0 | no fault | 7 | no | multipoint |
| `case01-big1` | sdwan-case01-ha-exstart-big | 78 | Otto case 01 (Four Peers, Two Pairs) | 12 | no |  |
| `case01-c` | sdwan-case01-ha-exstart | 12 | Otto case 01 (Four Peers, Two Pairs) | 0 | yes |  |
| `case01-d` | sdwan-case01-ha-exstart | 12 | Otto case 01 (Four Peers, Two Pairs) | 10 | yes |  |
| `case01-e` | sdwan-case01-ha-exstart | 12 | Otto case 01 (Four Peers, Two Pairs) | 22 | yes |  |
| `case01-ld1` | sdwan-case01-ha-exstart-long-decoy | 44 | Otto case 01 (Four Peers, Two Pairs) | 6 | no |  |
| `case01-n2` | sdwan-case01-ha-exstart-noise | 12 | Otto case 01 (Four Peers, Two Pairs) | 3 | yes |  |
| `case01-sn3` | sdwan-case01-ha-exstart-scale-noise | 44 | Otto case 01 (Four Peers, Two Pairs) | 12 | no |  |
| `case03-a` | sdwan-case03-ha-restored-routing-dead | 12 | Otto case 03 (HA Restored, Routing Dead) | 0 | yes |  |
| `case03-b` | sdwan-case03-ha-restored-routing-dead | 12 | Otto case 03 (HA Restored, Routing Dead) | 1 | yes |  |
| `case03-big1` | sdwan-case03-ha-restored-routing-dead-big | 78 | Otto case 03 (HA Restored, Routing Dead) | 25 | no |  |
| `case03-c` | sdwan-case03-ha-restored-routing-dead | 12 | Otto case 03 (HA Restored, Routing Dead) | 9 | yes |  |
| `case03-d` | sdwan-case03-ha-restored-routing-dead | 12 | Otto case 03 (HA Restored, Routing Dead) | 9 | yes |  |
| `case03-ld1` | sdwan-case03-ha-restored-routing-dead-long-decoy | 44 | Otto case 03 (HA Restored, Routing Dead) | 6 | no |  |
| `case03-n2` | sdwan-case03-ha-restored-routing-dead-noise | 12 | Otto case 03 (HA Restored, Routing Dead) | 3 | yes |  |
| `case03-sn2` | sdwan-case03-ha-restored-routing-dead-scale-noise | 44 | Otto case 03 (HA Restored, Routing Dead) | 12 | no |  |
| `faultdemo2` | clos-2s4l4h-faultdemo | 10 | link_loss; bgp_session_shutdown; daemon_freeze; telemetry_si | 0 | yes |  |
| `faultdemo4` | clos-2s4l4h-faultdemo | 10 | link_loss; bgp_session_shutdown; daemon_freeze; telemetry_si | 0 | yes |  |
| `mtu-big2` | sdwan-mtu-silent-drops-big | 78 | meeting notes (MTU incident; inventory record stale) | 24 | no |  |
| `mtu-dbg1` | sdwan-mtu-silent-drops | 12 | meeting notes (MTU incident; inventory record stale) | 0 | no |  |
| `smoke4` | clos-2s4l4h | 10 | no fault | 0 | yes |  |

Prefixes: `b…` research backbone, `case01`/`case03` the two SD-WAN cases, `mtu`/`bh` constructed SD-WAN incidents,
`bmulti` the multipoint discovery lab (records only), `bcal` calibration, `smoke`/`faultdemo` early checks.
