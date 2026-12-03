<!-- cost_usd=0.3117891 turns=33 duration_ms=47047 -->
## Site aab is still unreachable (as of 14:06 UTC)

The ticket reports that aab-2 became master. That happened because aab-1, the primary gateway, kept restarting. Probes from hq, aaa and aac to host3 have been at **100% loss since about 14:05:30**.

### Causes
1. **aab-1 restarted three times.** Its services came back at about 14:03:45, 14:04:25 and 14:05:05, each after a gap of roughly 15–20 s in its telemetry. aab-2 took over each time and handed back when aab-1 returned. I found nothing in the logs that explains why it restarted.
2. **aab-1 is filtering out all its OSPF routes, which explains the current outage.** It has `ip protocol ospf route-map RM-OSPF-IN` with `route-map RM-OSPF-IN deny 10`.
   - Its OSPF neighbours (hq-1 and aaa-1) are Full and 21 routes are in the routing table.
   - OSPF routes in the forwarding table dropped from 15 to 0 between 14:05:22 and 14:05:27, leaving only the default route via the ISP.
   - The same lines are in the central intended config. I saw no log entry showing who added them or when.
3. **The standby, aab-2, can't take over properly.** Its `ospfd` died at 14:04:35, and restarts at 14:04:41 and 14:05:41 failed. The next retry was due in about 101 s when I checked. While it was master from 14:04:54 to 14:05:09, it had no working OSPF.

### What to do, in order
1. **Remove the route-map from aab-1**, in both the running and central config. Then check that OSPF routes return to the forwarding table and probes to host3 recover.
2. **Don't fail over to aab-2 yet.** Find out why `ospfd` exited and won't start, then restart it and confirm its OSPF config loads.
3. **Investigate the aab-1 restarts** using power, console or hypervisor logs and any crash dumps. If they recur once aab-2 is healthy, consider keeping aab-2 as master.
4. **Check change history** to find where the `RM-OSPF-IN` filter came from.

I submitted the diagnosis as **ongoing**, with 0.87 confidence. I couldn't change anything on the routers, so none of these fixes have been applied.
