<!-- cost_usd=0.9706355000000001 turns=66 duration_ms=132177 -->
## aab site: the HA flapping has paused, but the site is still broken (as of 10:59:38 UTC)

**aab-1 is master and its 26 OSPF neighbours are Full, but it installs no OSPF routes.** Neighbour and tunnel checks on it will look healthy.

| # | Problem | Evidence | State |
|---|---|---|---|
| 1 | **aab-1 restarted three times**, which is why aab-2 became master (the ticket) | Uptime reset at about 10:57:22, 10:58:02 and 10:58:42 | Up for 55 s at pickup. The next expected restart (about 10:59:22) didn't happen, but it's too early to call it fixed. Cause unknown. |
| 2 | **aab-1 blocks all OSPF routes** with `ip protocol ospf route-map RM-OSPF-IN` (deny) | Installed OSPF routes fell from 219 to 0 between 10:59:02 and 10:59:07, while 267 are still learned. host3 now receives about half as much as it sends. | **Ongoing.** Only the default route to the ISP is left for remote sites. |
| 3 | **ospfd is down on aab-2** (the standby) | Died at 10:58:13; restarts failed at 10:58:18 and 10:59:23 | **Ongoing.** aab-2 had no OSPF neighbours when it took over at 10:58:31. |

## What to do, in order
1. **Restore routing on aab-1:** remove the `ip protocol ospf route-map RM-OSPF-IN` line and the route-map. Check that about 219 OSPF routes are installed again and that host3 reaches remote sites.
2. **Fix the central config too.** aab-1's centrally held config contains the same lines, so a push or restart could bring them back. aab-2 and aaa-1 don't have them. Check change history, as I found no log showing who added them.
3. **Repair ospfd on aab-2.** The restart script reports `pid 33 not running`, so look for a stale pid file and collect logs.
4. **Investigate why aab-1 restarted:** console, hypervisor or power logs, crash dumps and watchdog records. I saw no orderly shutdown messages, and memory was flat.
5. **Don't fail over to aab-2 or reboot aab-1** while aab-2 has no OSPF. Watch aab-1's uptime for at least 10–15 minutes.

## Reading the alerts
Alerts lag device events by about 25 s or more. The latest "host down" and tunnel-down alerts for aab-1 appear to come from the earlier restart, not a new one.

Sites **bag** and **baj** also logged HA and tunnel alerts. Some line up with aab-1's restarts, but I didn't investigate the tunnels to bag-2 and baj-2, so check those separately.

I submitted the diagnosis with confidence 0.85. The route filter and the aab-2 ospfd failure are directly observed. That remote traffic is being lost via the ISP line is inferred from the routing table and traffic counters. I made no changes to any device.
