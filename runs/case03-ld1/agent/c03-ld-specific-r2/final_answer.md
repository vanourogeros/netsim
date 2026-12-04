<!-- cost_usd=0.8419517 turns=41 duration_ms=69720 -->
**Diagnosis submitted: the problem is still ongoing.** Site aab was cut off from the other sites from about 00:32:20, and probes were still showing 100% loss at 00:32:52.

## What's wrong
| # | Device | Fault | Evidence |
|---|---|---|---|
| 1 | aab-1 (primary) | **Repeated restarts**, which triggered the ticket | It came back up at 00:30:37, 00:31:17 and 00:31:57, each time after about 15–20 s of silence. aab-2 took over as master each time, and aab-1 then preempted it. |
| 2 | aab-1 | **OSPF routes blocked from the forwarding table** by `route-map RM-OSPF-IN deny 10`, applied via `ip protocol ospf` | OSPF neighbors are Full, with 123 OSPF routes in the routing table and none in the forwarding table. It took effect around 00:32:22. |
| 3 | aab-2 (secondary) | **`ospfd` is dead** | It died at 00:31:27, and restarts failed at 00:31:32 and 00:32:37. aab-2 has no OSPF routes. |

aab-1 is currently master but can't forward to other sites. If it restarts again, aab-2 can't take over that traffic either.

## Actions, in order
1. **Remove the route-map from aab-1**, in both the running config and the central intended config, so it isn't pushed again. Then check that routes are installed and probes recover.
2. **Repair `ospfd` on aab-2** and check its config against intent, since the running config currently shows no OSPF settings.
3. **Investigate the aab-1 restarts** (power, hardware, console and crash logs).
4. **Once aab-2 is healthy, consider keeping it as master** (disable preemption or lower aab-1's priority) until aab-1 proves stable.
5. **Find out who or what changed the aab-1 config.**

## Limits
- **Restart cause:** telemetry doesn't show whether it was a full reboot or a crash of the software stack, or what triggered it. No new restart was seen after 00:31:57, but that is too short a window to call aab-1 stable.
- **`ospfd` failure:** the logs don't say why it died or why it won't start.
- **Separate issue at aac:** host4 had heavy loss to all sites from about 00:23 to 00:26 and had recovered by 00:26:30. I didn't establish the cause, so follow it up separately.

I put confidence at 0.85. I made no changes to any device.
