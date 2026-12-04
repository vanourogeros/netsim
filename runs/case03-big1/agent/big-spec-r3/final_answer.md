<!-- cost_usd=0.6881536000000001 turns=51 duration_ms=69807 -->
**Site aab is not healthy yet, so don't close the ticket.** I submitted the diagnosis with confidence 0.8. I changed nothing, since my access is read-only.

## What happened
| Time (UTC) | Event |
|---|---|
| 10:57:11 | aab-2 takes over as master |
| 10:57:22 | aab-1 uptime resets to 0 (it had been up about 40 days) |
| 10:57:27 | aab-1 takes mastership back |
| 10:57:51 → 10:58:07 | Same cycle again (reboot at 10:58:02) |
| 10:58:13 | **ospfd dies on aab-2** |
| 10:58:31 → 10:58:47 | Third cycle (reboot at 10:58:42); this takeover raised the ticket, and aab-2 had no OSPF neighbours |

## Three problems
1. **aab-1 keeps rebooting (this triggered the ticket).** It rebooted three times, about 40 s apart. The cause is unknown: CPU and memory are flat and I saw no clean-shutdown messages. Check console, hypervisor, power, watchdog and crash dumps.
2. **aab-2 can't back it up.** ospfd is still down, and restarts failed at 10:58:18 and 10:59:23.
3. **aab-1 doesn't install any OSPF routes.** A deny-all filter (`ip protocol ospf route-map RM-OSPF-IN`) leaves 0 of 267 OSPF routes in its forwarding table, although its neighbours show Full. The filter is also in the central intended config, so a redeploy would keep it. I don't know when it was added.

## Current state (10:59:38)
- **aab-1:** it is master and has stayed up for about 55 s. That is longer than the earlier cycles, but too short to say the reboots have stopped.
- **Impact:** LAN traffic through the gateway address has no OSPF-learned path to remote sites. I inferred this from the routing table; no LAN flow records were available to confirm it.

## Actions, in order
1. Remove the route-map from aab-1, both running and central config, and confirm OSPF routes install. Find out who added it and why.
2. Restart ospfd on aab-2, clearing the stale-pid problem if needed, and collect logs on why it crashed.
3. Investigate the aab-1 reboots, with on-site or vendor help if needed.
4. Once aab-2 is healthy, consider keeping it as master (lower aab-1's priority or set `nopreempt`) until aab-1 is proven stable. Don't move mastership to it before then.
5. Watch aab-1 uptime for at least 15–30 minutes and test reachability from host3 (172.16.3.10) to remote sites.

**Separate items:** the DHCP pool on 172.16.3.0/24 reports no free leases and is worth its own check. Both gateways also show NTP and disk-usage warnings, and aab-2 logs a full connection-tracking table. I found nothing tying these to this ticket.
