<!-- cost_usd=0.7134664 turns=45 duration_ms=61560 -->
## Site aab is down now (still ongoing at 14:29:37)

The ticket is real, but aab-2 taking master is only part of it. From other sites, `172.16.3.0/24` is unreachable: host1 to host3 has lost 100% of probes since about 14:29:05, and probes from host3 outbound are also all lost.

| # | Device | Fault | Evidence | State |
|---|---|---|---|---|
| 1 | **aab-1** | An OSPF deny route-map (`RM-OSPF-IN`, applied with `ip protocol ospf`) keeps all OSPF routes out of the forwarding table | OSPF routes in the forwarding table fell from 117 to 0 between 14:29:00 and 14:29:05. 123 remain in the routing table, and the adjacencies to hq-1 and aaa-1 show Full | **Causing the current outage** |
| 2 | **aab-1** | Repeated restarts | Cold starts at 14:27:22, 14:28:02 and 14:28:42, with gaps in interface counters before them. aab-2 took master each time, which is what raised the ticket | None seen since 14:28:42; cause unknown |
| 3 | **aab-2** | `ospfd` is dead | It died at 14:28:12, and restarts failed at 14:28:17 and 14:29:22. The site was cut off while aab-2 was master from 14:28:30 to 14:28:46 | Still down, so there is no working standby |

## What to do, in order
1. **Remove the route-map on aab-1**, both the `ip protocol ospf route-map RM-OSPF-IN` line and the route-map itself. It is also in aab-1's central intended config, so remove it there too or it may come back. Then check that about 117 OSPF routes are installed and probes recover.
2. **Don't fail over to aab-2 as a workaround.** It can't route until `ospfd` is fixed.
3. **Recover `ospfd` on aab-2** while it is backup. The "pid 33 not running" error suggests checking for stale process state, and the original crash cause still needs finding. Test failover afterwards.
4. **Investigate aab-1's restarts**: power, console and crash logs, and any scheduled or manual action. If they continue, keep it from taking master once aab-2 is healthy.
5. **Check change records** for who added the route-map.

## What I couldn't establish
- I found no log showing why aab-1 restarted, or when or by whom the route-map was added. The timing of the route-map comes from the route counts.
- The central configs also mark the tunnel interfaces `ospf passive`, unlike the running configs. aaa-1 shows the same difference while working normally, so I didn't count it as a fault. Check this before pushing any central config to a device.
- `/var/log` is at 86–89% on both aab gateways. I found no link to this incident, but it's worth cleaning up.

I submitted the diagnosis as **ongoing**, with confidence 0.85. I made no changes to any device.
