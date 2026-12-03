<!-- cost_usd=0.5993045 turns=35 duration_ms=51412 -->
## aab site outage: diagnosis submitted, still ongoing at 14:29:37 UTC

**Site aab is currently cut off from the other sites.** In the latest samples, probes from host3 to every other site show 100% loss. The `NURSE:PACEMAKER:SEC:MASTER` alert on aab-2 is only a symptom; I found three problems behind it.

| # | Device | Problem | Evidence | State |
|---|---|---|---|---|
| 1 | aab-1 (primary) | **Route-map blocks all OSPF routes** (`route-map RM-OSPF-IN deny 10` with `ip protocol ospf route-map RM-OSPF-IN`) | OSPF routes in the forwarding table dropped from 117 to 0 between 14:29:00 and 14:29:05. They are still in OSPF's routing table. | **Active, causing the current outage** |
| 2 | aab-1 | **Repeated restarts**, about every 40 s | It came back at about 14:27:22, 14:28:02 and 14:28:42, after telemetry gaps of about 20 s. aab-2 took over as master each time, including at 14:28:30 (this ticket). | Up since the last restart, but could recur |
| 3 | aab-2 (secondary) | **`ospfd` is dead** | It exited at 14:28:12, and restarts at 14:28:17 and 14:29:22 failed. | Still down |

### What to do, in order
1. **Remove the route-map and the `ip protocol ospf` line on aab-1.** Then check that the routes are back in the kernel and that host3 probes recover.
2. **Remove the same lines from aab-1's central config**, which also contains them, so they aren't pushed back. Find out who added them.
3. **Check why aab-1 keeps restarting** (power, hardware, console and crash logs), and replace it or its power source if needed.
4. **Repair `ospfd` on aab-2.** Don't fail over to it until it has OSPF neighbours and routes again; right now it can't route for the site.

### Caveats
- **Confidence is about 0.87.**
- **Restart cause:** I inferred the restarts from the telemetry gaps and fresh service startups. Nothing I saw shows why they happen.
- **Route-map origin:** I found no log entry for when it was applied. The timing comes from the forwarding-table metrics.
- **`ospfd` failure:** The logs don't say why it exited or why it won't start.
- **Other observations:** `/var/log` is at 86–89% on the two aab gateways, with no demonstrated link to this incident. aab-1's ISP line probes are up.

I made no changes to any device; my access is read-only.
