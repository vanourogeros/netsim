<!-- cost_usd=0.38547739999999997 turns=36 duration_ms=60277 -->
## aab ticket: site aab is still cut off (diagnosis submitted, confidence 0.9)

**Status: ongoing.** At 14:37, probes to and from host3 (aab) showed 100% loss. Probes among the other sites sampled showed 0% loss.

### What's wrong
1. **aab-1 (primary) restarted repeatedly, which triggered the ticket.**
   - It went silent at about 14:34:47, 14:35:27 and 14:36:07, and cold-started again about 15 s later each time.
   - aab-2 took over as VRRP master after each drop.
   - The stale pid file and lack of shutdown messages point to unclean stops. Telemetry doesn't show whether it was power, hardware or a crash.
   - No fourth restart had occurred by 14:37:17.

2. **aab-1 is blocking all OSPF routes, which is keeping the site down now.**
   - It has `route-map RM-OSPF-IN deny 10` applied through `ip protocol ospf route-map RM-OSPF-IN`.
   - Its OSPF neighbours show Full, but no OSPF routes are installed for forwarding. The count dropped from 15 to 0 between 14:36:38 and 14:36:42.
   - aab-1 is currently VRRP master.
   - The same lines are in the central intended config. I saw no log showing who added them.

3. **aab-2 (secondary) has no working OSPF.**
   - `ospfd` died at 14:35:52, and restarts failed at 14:35:57 and 14:37:02.
   - It's waiting on a 120 s retry backoff, so it can't currently take over.

### What to do, in order
1. **Remove the route-map on aab-1**, both the `ip protocol ospf` line and the route-map itself. Then check that routes install and host3 probes recover.
2. **Remove it from the central config too**, so it isn't pushed back, and find out where it came from.
3. **Don't force a failover to aab-2** until its `ospfd` is fixed. Check for stale pid or socket files, core dumps and `/var/log` space (80–89% in its health checks).
4. **Investigate aab-1's restarts** (power, PDU, hardware or host logs). If it drops again before aab-2 is repaired, the site has no healthy gateway.

### Also check
The central configs for aab-1 and aab-2 mark the GRE tunnels `ip ospf passive`, but aab-1's running config doesn't. Review this before pushing either config, because applying it would stop the tunnel adjacencies.

I made no changes to any device.
