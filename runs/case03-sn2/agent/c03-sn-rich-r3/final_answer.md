<!-- cost_usd=0.5029275 turns=40 duration_ms=58723 -->
## aab: ticket diagnosis (as of 14:29:37 UTC)

**Status: ongoing.** In the latest probe buckets, host3 at site aab has 100% loss to all other sites. I submitted the diagnosis with confidence 0.9.

### What raised the ticket
aab-1, the primary gateway, came back from a cold start three times, at 14:27:22, 14:28:02 and 14:28:42. Each outage moved VRRP master to aab-2, and aab-1 took it back on return. The ticket opened at 14:28:32, just after the third takeover. I read this as reboots or power cycling: all services restarted, keepalived found stale pid files, telemetry has gaps and no shutdown was logged.

### Faults
1. **aab-1 blocks its own routes (the current outage).** `route-map RM-OSPF-IN deny 10`, applied through `ip protocol ospf route-map RM-OSPF-IN`, took effect around 14:29:00–14:29:05.
   - OSPF adjacencies are Full and the routing table holds 123 OSPF routes, but none are installed for forwarding.
   - aab-1 is currently master, so site traffic goes through it.
   - The same lines are in the centrally held config, so a reboot or config push could reapply them.
2. **aab-1 reboots.** There has been none since 14:28:42, but that is under a minute of history, and I found no cause.
3. **aab-2 has no working standby routing.** `ospfd` died at 14:28:12 and restarts failed at 14:28:17 and 14:29:22. It couldn't route between sites during the 14:28:30 takeover. The crash cause isn't visible in the logs I checked.

### Actions, in order
1. Remove the `ip protocol ospf route-map` line and the route-map from aab-1. Confirm routes are installed and host3 probes recover.
2. Remove the same lines from the central config and find out who added them.
3. Restore `ospfd` on aab-2 and collect any crash logs or core files.
4. Check power, hardware, console and reboot reason on aab-1, and keep watching it.
5. **Don't fail over to aab-2 until its `ospfd` is healthy.** After that, consider keeping it as master until aab-1 proves stable.

**Housekeeping:** `/var/log` is at 89% on aab-1 and 87% on aab-2. aab-1 also logged a DHCP "no free leases" message. I haven't linked either to this outage.

I made no changes to any device.
