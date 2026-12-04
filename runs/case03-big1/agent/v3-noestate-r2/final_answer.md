<!-- cost_usd=1.04656 turns=65 duration_ms=119286 -->
## Site `aab`: the problem is still ongoing, even though the ticket says it seems fine

The ticket doesn't name a site. I attribute it to `aab` (172.16.3.0/24) based on the repeated failovers and faults found there. Telemetry only goes back to about 10:56, so I can't check earlier interruptions.

| # | Problem | When (UTC) | State at 10:59:38 |
|---|---|---|---|
| 1 | `aab-1` (primary) rebooted three times, cause unknown, with VRRP failing over each time | about 10:57:22, 10:58:02, 10:58:42 | Up for only about 55 s, so not proven stable |
| 2 | `aab-1` has a route-map that keeps all OSPF routes out of its forwarding table | since 10:59:02–10:59:07 | **Active, the current outage** |
| 3 | `ospfd` on `aab-2` (standby) crashed and restarts keep failing | since 10:58:13 | **Down, so no working redundancy** |

**Current outage:** `aab-1` has `route-map RM-OSPF-IN deny 10` applied through `ip protocol ospf route-map RM-OSPF-IN`. It has 267 OSPF routes learned but none installed, so traffic to other sites goes out the internet default route. OSPF neighbours still show Full, so it can look healthy. I found no log showing who applied it. It was applied after the ticket was opened (10:58:33).

### What to do, in order
1. **Remove the route-map on `aab-1`**, both the `ip protocol` line and the route-map itself. Check that about 219 OSPF routes are installed again and inter-site traffic works.
2. **Remove it from the central intended config for `aab-1` too**, or it may be pushed again. Check the change history.
3. **Fix `ospfd` on `aab-2`.** The restart logs show `pid 33 not running` and `Failed to start ospfd!`. Don't force a failover to it before this is fixed.
4. **Investigate the `aab-1` reboots** (power, console and crash logs, hardware). Once `aab-2` is healthy, consider making it master until `aab-1` proves stable.
5. **Tell the customer it isn't resolved**, and keep watching `aab-1` uptime, VRRP state and installed route count.

### Separate issue
`bag-2` and `baj-2`, both secondary gateways, have repeated 10–15 s losses on their ISP lines, with tunnels dropping at the same time. I didn't establish any user impact, but it's worth its own ticket.

I submitted the diagnosis with confidence 0.85. I made no changes to any device.
