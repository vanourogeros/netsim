<!-- cost_usd=0.5379517 turns=37 duration_ms=56903 -->
## Site aab is still cut off

At 00:32:52, probes between host3 and both host1 (HQ) and host2 (aaa) were at 100% loss. There are three separate faults, and I submitted the diagnosis as **ongoing** (confidence 0.88).

| # | Device | Fault | Evidence |
|---|---|---|---|
| 1 | aab-1 (primary) | **Repeated restarts** | It went dark about 00:30:17–:37, 00:30:57–31:17 and 00:31:37–:57. All daemons restarted and line probes dropped to 0. aab-2 took over as VRRP master each time, which is what raised the ticket. |
| 2 | aab-1 | **OSPF route filter blocking all routes (main cause of the current outage)** | `ip protocol ospf route-map RM-OSPF-IN`, where the route-map is a bare `deny 10`. Neighbours are Full and there are 123 OSPF routes in the RIB, but 0 in the forwarding table. The table dropped from 117 to 0 between 00:32:17 and 00:32:22, and host3→host1 has been fully down since about 00:32:20. |
| 3 | aab-2 (secondary) | **`ospfd` is dead** | It exited at 00:31:27, and restarts failed at 00:31:32 and 00:32:37. The site currently has no working standby. |

aab-1 has been master again since 00:32:01. Traffic recovered briefly around 00:32:08–00:32:18, then the filter cut it off.

## What to do, in order
1. **Remove the filter on aab-1.** Take out both the `ip protocol` line and the route-map, in the running config **and** the central intended config, which also contains it. Then check that OSPF routes are back in the forwarding table and probes recover.
2. **Don't force a failover to aab-2** yet, because it has no OSPF routes.
3. **Repair `ospfd` on aab-2.** Find out why it exited and won't start.
4. **Investigate the aab-1 restarts:** power, hardware, console or crash logs, and hypervisor events. Once aab-2 is healthy, consider disabling preemption or leaving aab-2 as master until aab-1 proves stable.
5. **Check the change history** to find who or what added the route-map.

## What I couldn't determine
- **Restart trigger:** the telemetry doesn't show whether it's power, hardware or software.
- **Filter origin:** I found no log entry mentioning the route-map. The timing of its effect comes from the route counts and probes.
- **Other log noise:** the disk usage warnings, DHCP "no free leases" and conntrack messages also appear well before the incident. I haven't linked them to it, but they are worth a separate follow-up.
