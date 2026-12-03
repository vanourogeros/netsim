<!-- cost_usd=0.6727106 turns=33 duration_ms=46848 -->
**Site aab (172.16.3.0/24) is still cut off from all other sites.** host3 probes have shown 100% loss since about 14:29:10, after heavy loss from about 14:29:00. I've submitted the diagnosis (confidence 0.88).

## Causes

| # | Device | Problem | Evidence |
|---|---|---|---|
| 1 | aab-1 | **Repeated restarts**, which triggered your ticket | All services came back at 14:27:22, 14:28:02 and 14:28:42, with stale pid files, no clean shutdown logged and gaps in counters. aab-2 took over as master each time, and aab-1 then reclaimed it. |
| 2 | aab-1 | **OSPF route-map deny, causing the current outage** | `ip protocol ospf route-map RM-OSPF-IN` with `deny 10`. OSPF routes in the forwarding table fell from 117 to 0 between 14:29:00 and 14:29:05. There are now 123 OSPF routes learned and 0 installed, while the neighbors that are up still show Full. |
| 3 | aab-2 | **ospfd is down** | It crashed at 14:28:12, and restarts at 14:28:17 and 14:29:22 failed. While aab-2 was master from 14:28:30 to 14:28:46, the site had total loss. |

aab-1 is currently VRRP master and aab-2 is backup.

## Actions, in order
1. **Remove the route-map on aab-1** from both the running config and the central config, which also contains it. Then check that about 117 OSPF routes are installed again and that host3 probes recover.
2. **Don't fail over to aab-2** yet, because it has no OSPF routes.
3. **Repair ospfd on aab-2:** find out why it crashed and won't start, then confirm its neighbors and routes.
4. **Investigate aab-1's restarts** (power, hardware, crash logs, console). Telemetry doesn't show why they happened, and "reboot or power" is my inference from the symptoms. No further restart has appeared since 14:28:42, but that is too short a window to call it fixed.
5. **Check change records** for who added `RM-OSPF-IN` around 14:29. I found no log entry for the change.
6. **Lower priority:** `/var/log` is 86–89% full on both aab gateways.
