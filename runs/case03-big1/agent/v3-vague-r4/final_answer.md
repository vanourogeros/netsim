<!-- cost_usd=1.4009056999999998 turns=71 duration_ms=114930 -->
**Site aab is still down for inter-site traffic, even though the ticket says things seem fine.** The ticket names no site; I picked aab from the alerts and telemetry, so please confirm that with the customer. I've submitted the diagnosis. Times are UTC, 2026-12-04, as of 10:59:38.

| When | What happened |
|---|---|
| ~10:57:22, 10:58:02, 10:58:42 | The primary gateway, aab-1, rebooted three times. Each time the secondary, aab-2, took over for about 16 s. These are most likely the short interruptions users noticed. The cause of the reboots is unknown. |
| 10:58:13 | The OSPF routing process (`ospfd`) on aab-2 died, and both restart attempts since have failed. aab-2 had no working OSPF during the third takeover. |
| ~10:59:02–10:59:07 | aab-1, currently active, stopped installing OSPF routes: 219 dropped to 0, while it still learns 267. A `route-map RM-OSPF-IN deny 10` filter blocks them all. This began after the ticket was opened. |

**What to do, in order:**
1. **Remove the filter on aab-1:** delete `ip protocol ospf route-map RM-OSPF-IN` and the `route-map RM-OSPF-IN deny 10` entry. Then check that about 219 OSPF routes are installed again and that aab can reach HQ and the other sites.
2. **Fix the central config too:** it contains the same lines, so a reboot or config push could bring them back. Find out who added them; I found no log entry showing that.
3. **Restore `ospfd` on aab-2:** until then the site has no usable backup.
4. **Investigate the aab-1 reboots:** check console or boot reason, power and hardware. It had been up only about 56 s, so they could recur.
5. **Keep the ticket open:** don't force a failover or reboot aab-1 as a workaround while aab-2 is broken.

I also saw connection-tracking table full, DHCP "no free leases", NTP and disk warnings, and alerts at other sites. I haven't shown any of them to be part of this problem, and I didn't investigate the other sites' ISP or site-down alerts.
