<!-- cost_usd=0.5569955000000001 turns=35 duration_ms=57642 -->
## The problem is still ongoing: site aab (172.16.3.0/24) is cut off

The customer reports that things are fine again, but probes show 100% loss between aab and the other sites since about 14:29:10. In the latest window, probes from HQ to every other site are clean.

### What happened (UTC)

| Time | Event |
|---|---|
| ~14:27:05–14:27:22 | `aab-1` (primary) goes silent and restarts; `aab-2` takes over, then hands back |
| ~14:27:45–14:28:02 | Second `aab-1` restart, same failover and failback |
| 14:28:12 | `ospfd` dies on `aab-2` (backup); restarts fail at 14:28:17 and 14:29:22 |
| ~14:28:25–14:28:42 | Third `aab-1` restart; `aab-2` takes over without OSPF, so the site is fully cut off |
| ~14:28:46–14:29:00 | `aab-1` is master again and has its OSPF routes back |
| 14:29:00–14:29:05 | OSPF routes in `aab-1`'s forwarding table drop from 117 to 0, and the outage continues |

### Current faults
1. **`aab-1` is blocking its own OSPF routes.** It has `route-map RM-OSPF-IN deny 10` applied through `ip protocol ospf route-map RM-OSPF-IN`. Its neighbors are still Full and it is still VRRP master, so no failover is triggered. The same lines are in the central intended config. I found no log showing who or what added them.
2. **`aab-2` has no working OSPF,** so failing over to it now would not help.
3. **`aab-1` is unstable.** The restarts show no shutdown messages and leave stale keepalived PID files, which points to a crash or power loss. Telemetry doesn't show the trigger, and it could happen again.

### What to do, in order
1. Remove the route-map and the `ip protocol ospf` line from `aab-1`, both on the device and in the central config. Then check that routes are installed and probes recover.
2. Get `ospfd` running again on `aab-2` and find out why it won't start.
3. Investigate power, hardware and crash logs on `aab-1`. Once `aab-2` is healthy, consider making it the preferred master until `aab-1` is stable.
4. Before any config push, check the `ip ospf passive` lines on the tunnel interfaces in the central config (seen for `aab-1` and `aaa-1`). `aab-1`'s running config doesn't have them, and applying them could stop OSPF neighbors forming.
5. Clean up `/var/log`, which is at 89% on `aab-1` and 87% on `aab-2`.
6. Tell the customer the issue is **not** resolved, and confirm that their affected users are at site aab.

**Limits:** telemetry only starts at about 14:26:30, so I couldn't check any interruptions earlier today. I didn't treat the loss across many sites in the first few seconds of that window as a fault, because it coincides with start-up.

I submitted the diagnosis as **ongoing**, with confidence 0.9. I made no changes to any device.
