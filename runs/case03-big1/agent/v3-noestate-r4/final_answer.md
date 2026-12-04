<!-- cost_usd=0.8479113 turns=53 duration_ms=123005 -->
I've submitted the diagnosis and I'm now writing up the summary for you.

## Site aab is still broken, although the customer says it's fine

This assumes the ticket is about **site aab**. The ticket names no site, but aab is the only one where I found a gateway reboot and HA flapping. State is as of 10:59:38 UTC; my confidence is 0.85.

| When (UTC, approx.) | What happened |
|---|---|
| 10:57:08–10:57:27 | aab-1 (primary) rebooted. aab-2 took over, then aab-1 took the master role back. |
| 10:57:47–10:58:08 | aab-1 rebooted again, with the same failover and failback. |
| 10:58:13 | `ospfd` crashed on aab-2 (standby). Automatic restarts at 10:58:18 and 10:59:23 failed. |
| 10:58:27–10:58:50 | Third aab-1 reboot. aab-2 took over with no OSPF neighbours, so the site had no overlay connectivity. |
| 10:59:02–10:59:07 | **aab-1 dropped all OSPF routes from forwarding (219 → 0). This is still the case.** |

**Current fault:** aab-1 is master and its OSPF neighbours are up, but `route-map RM-OSPF-IN deny 10`, applied via `ip protocol ospf`, keeps every OSPF route out of the forwarding table. Traffic to other sites has no overlay route. Internet access probably still works, which may explain why it looks fine. The same lines are in the central intended config for aab-1. I found nothing showing who applied them or when they were added there.

## What to do, in order
1. **Remove the route-map on aab-1** after a quick check with the change owner, then confirm that about 219 OSPF routes are installed and other sites are reachable.
2. **Remove it from the central config too.** Don't just push that config: it also marks tunnel interfaces `ip ospf passive`, unlike what's running on aab-1.
3. **Recover `ospfd` on aab-2.** Until then, don't fail over to it.
4. **Find out why aab-1 rebooted three times** (console, crash dumps, power, hardware). The logs I checked don't show a cause. It had been up only about 55 seconds, so don't consider it stable yet.
5. **Tell the customer it isn't resolved**, and have them test access to other sites after the fix.

## Separate items to follow up
- **ISP line drops:** the standby gateways bag-2 and baj-2 lose their lines for a few seconds roughly every 45 seconds.
- **Unexplained alerts:** the aab-1 tunnel-down and host-down alerts at 10:59:21–26 don't match what hq-1's tunnel metric and OSPF uptime show. Re-check them. I also didn't investigate the batch of tunnel alerts around 10:58:22 or those for bak-2.
- **Housekeeping:** aab-2 and hq-1 log full connection-tracking tables. aab-2's `/var/log` is at 88%, and the aab LAN reports no free DHCP leases.
