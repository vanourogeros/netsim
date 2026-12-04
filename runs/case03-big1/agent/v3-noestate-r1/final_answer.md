<!-- cost_usd=0.8115806 turns=46 duration_ms=90772 -->
## Site aab is still broken, although the customer says it seems fine

The ticket names no site. I identified **aab** (LAN 172.16.3.0/24) from the telemetry, so please confirm that with the customer. The ticket was opened at 10:58:33, before the latest fault began. Times below are UTC.

| When | What happened |
|---|---|
| 10:57:23, 10:58:03, 10:58:43 | **aab-1** (primary) restarted abruptly after about 40 days up, and VRRP failed over and back each time. These are the short interruptions. The cause is unknown. |
| 10:58:13 onwards | `ospfd` on **aab-2** (standby) died, and restarts at 10:58:18 and 10:59:23 failed. The third failover landed on a gateway with no OSPF routes. |
| About 10:59:02–10:59:07 onwards | **aab-1** stopped installing any OSPF route: 267 learned, **0 in the forwarding table**. Its neighbours all show Full, so it can look healthy at a glance. |

The current block comes from `ip protocol ospf route-map RM-OSPF-IN` with `route-map RM-OSPF-IN deny 10`. It is in aab-1's running config **and** in the central intended config. I found nothing showing who added it.

## What to do now
1. **Remove both route-map lines from aab-1**, then check that OSPF routes are back in the forwarding table and remote sites are reachable.
2. **Remove them from the central config too**, so a push doesn't bring them back, and check the change records.
3. **Don't fail over to aab-2** until its `ospfd` is running again. It is also logging a full connection-tracking table.
4. **Investigate aab-1's restarts** (console, crash data, power, hardware). It had been up only 55 seconds at my last reading, so I can't call it stable.
5. **Keep the ticket open** and tell the customer the problem isn't resolved.

## Separate follow-ups
- **Standby lines:** the lines on bag-2, baj-2 and bak-2 have had short drops. If the ticket actually came from one of those sites, revisit the diagnosis.
- **aac-1:** its second line (LINE-0072) was down for the whole period I checked, so this single-gateway site has no backup line.
- **Not investigated:** one-off tunnel alerts on the aaa and hq gateways at 10:58:22, and DHCP "no free leases" messages at several sites, including aab.

The alerts and logs I retrieved only start around 10:56, so I couldn't check for earlier interruptions today. I've submitted the diagnosis with 0.85 confidence; I made no changes to any device.
