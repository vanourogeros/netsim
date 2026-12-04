<!-- cost_usd=0.7858628 turns=57 duration_ms=104335 -->
## aab: ticket event has reverted, but the site is still impaired (as of 10:59:38Z)

**Why aab-2 became master:** aab-1 rebooted three times, coming back at about 10:57:22, 10:58:02 and 10:58:42. aab-2 took over each time and aab-1 preempted back. aab-1 has been master since 10:58:47. I saw no shutdown messages, only stale pid files afterwards, so it looks like a crash or power loss. **The root cause of the reboots is unknown.**

**What's broken now:**
1. **aab-1 is installing no OSPF routes.** `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf`, blocks them all. OSPF routes in the forwarding table fell from 219 to 0 between 10:59:02 and 10:59:07, although all 26 neighbours stayed up. The site has no overlay routing, only its default route to the ISP. The filter is in both the running and the central intended config. I found no log showing who added it.
2. **The standby can't cover.** `ospfd` on aab-2 crashed at 10:58:13 and restarts are failing. During its last turn as master (10:58:31–47) it had no overlay routes.

**What to do, in order:**
1. Remove the route-map and its `ip protocol ospf` line from aab-1, in both the running and central config. Check that about 219 OSPF routes are installed again.
2. Find out who made that change.
3. Recover `ospfd` on aab-2 and keep its logs and any core dump.
4. Investigate the aab-1 reboots (console, power, crash data). It could go down again.
5. Once aab-2 is healthy, consider making it master until aab-1 proves stable.

**Before any config resync:** aab-1's central config marks the tunnel interfaces `ip ospf passive`, but the running config doesn't. Pushing it as is could affect the adjacencies.

**Separate items I didn't investigate:**
- Several peers report tunnels to bag-2 and baj-2 down.
- aab-2 has logged "conntrack table full" drops.

I submitted the diagnosis with confidence 0.85.
