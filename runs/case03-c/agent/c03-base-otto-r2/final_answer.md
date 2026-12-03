<!-- cost_usd=0.423496 turns=36 duration_ms=51958 -->
## Site aab is still cut off from the other sites

At 14:06, probes between `host3` and the other sites show 100% loss. Probes from `host1` to `host2` and `host4` are clean. I've submitted the diagnosis as **ongoing**, with confidence 0.9.

The ticket itself (aab-2 becoming master) was VRRP behaving correctly, but there are three faults behind the outage.

| # | Device | Fault | Evidence | State |
|---|---|---|---|---|
| 1 | aab-1 (primary) | Restarted abruptly three times, about every 40 s | Came back at 14:03:45, 14:04:25 and 14:05:05. Counters and neighbours reset, and stale keepalived pid files were left behind. aab-2 took over each time, including at 14:04:54 (your ticket). | None seen since 14:05:05; cause unknown |
| 2 | aab-2 (standby) | `ospfd` is dead | It died at 14:04:35 and restarts at 14:04:41 and 14:05:41 failed. It has no OSPF routes. | **Still down** |
| 3 | aab-1 (current master) | A route-map blocks all OSPF routes from the forwarding table | `ip protocol ospf route-map RM-OSPF-IN` points to a `deny 10` entry. OSPF forwarding routes fell from 15 to 0 between 14:05:22 and 14:05:27, while neighbours stayed Full. | **Active; causing the current outage** |

## What to do, in order
1. **Remove the filter on aab-1:** delete `ip protocol ospf route-map RM-OSPF-IN` and the route-map. Then check that OSPF routes are installed and probes to `host3` recover.
2. **Fix the central config too:** the same lines are in the centrally held aab-1 config, so a push or reboot could bring them back. Find out who added them and when. I found no log of the change; the timing comes from the route counts.
3. **Don't fail over to aab-2 yet:** it can't reach remote sites. Restart `ospfd` there, and find out why it crashed and why the restart fails ("pid 33 not running").
4. **Investigate the aab-1 restarts:** check power, hardware or the hypervisor. Telemetry doesn't show why it restarted, and a few quiet cycles don't prove it has stopped.
5. **If aab-1 starts restarting again** after aab-2 is fixed, lower its VRRP priority or disable preemption so the master role stops bouncing.

I couldn't change anything on the devices, so none of these actions has been applied.
