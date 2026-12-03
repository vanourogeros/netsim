<!-- cost_usd=0.43922179999999994 turns=35 duration_ms=53392 -->
## Ticket NURSE:PACEMAKER:SEC:MASTER (aab-2 became master): outage still ongoing

**Site aab is currently cut off from remote sites.** Probes between host3 and host1 show 100% loss since about 14:29:05Z. Across the other sites, host3 loss was about 94% in the 14:29 minute.

### What's wrong
1. **aab-1 (primary) restarted three times.** Services came back at 14:27:22, 14:28:02 and 14:28:42, each after a polling gap of about 20 s. aab-2 took over at 14:27:10, 14:27:50 and 14:28:30, and aab-1 took mastership back each time. The ticket matches the third failover. I infer full restarts from the gaps and from all services starting fresh; telemetry doesn't show why.
2. **aab-1 is installing no OSPF routes (the current outage).** It has `route-map RM-OSPF-IN deny 10` applied with `ip protocol ospf route-map RM-OSPF-IN`.
   - OSPF routes in the forwarding table fell from 117 to 0 between 14:29:00 and 14:29:05.
   - OSPF still looks healthy: both neighbours are Full and 123 routes remain in the routing table. aab-1 also stays VRRP master.
   - Traffic to other sites therefore follows the default route to the ISP and is lost.
3. **aab-2's `ospfd` is down.** It died at 14:28:12, and restarts at 14:28:17 and 14:29:22 failed. The site has no working standby, and nothing got through while aab-2 was master from 14:28:30 to 14:28:46.

### What to do, in order
1. **Remove the route-map and its `ip protocol` line from aab-1**, then check that the OSPF routes return and probes recover.
2. **Remove the same lines from the central config for aab-1**, or the next push may bring them back. Check the change history to see who added them.
3. **Don't fail over to aab-2** until its `ospfd` is fixed.
4. **Repair `ospfd` on aab-2.** Its running config also shows no OSPF settings, so verify that after the restart.
5. **Investigate the aab-1 restarts** through console, power and crash logs. None has appeared since 14:28:42, but that is too short a window to call it fixed.
6. **Clean up `/var/log`** on both gateways (aab-1 is at 89%). I found nothing linking this to the outage.

I submitted the diagnosis as **ongoing**, with confidence 0.87. I made no changes to any device.
