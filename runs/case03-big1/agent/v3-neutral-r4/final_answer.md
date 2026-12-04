<!-- cost_usd=0.9150976999999999 turns=54 duration_ms=108322 -->
## Network interruptions: not resolved

The ticket doesn't name a site. I attributed it to **site aab** (172.16.3.0/24) based on the telemetry, so please confirm that with the customer.

### What's wrong
1. **The primary gateway aab-1 keeps resetting.** Its uptime dropped to zero at 10:57:22, 10:58:02 and 10:58:42 UTC, after about 40 days up. No orderly shutdown is logged, so it looks like a crash or power fault, but the cause isn't visible in the telemetry.
2. **Each reset interrupted the site twice.** Traffic failed over to the standby, aab-2, then moved back about 5 s after aab-1's failover service (keepalived) restarted.
3. **The standby is now broken.** The routing daemon (ospfd) on aab-2 died at 10:58:13, and restarts failed at 10:58:18 and 10:59:23. During the third failover, about 10:58:31–10:58:48, the active gateway had no OSPF routing. That was probably the worst interruption.

### Current state (10:59:38)
- aab-1 is active, with 26 OSPF neighbours and its tunnels up. It has only been up 55 s, so I can't call it stable.
- **aab has no working failover.** If aab-1 resets again, the site loses its overlay routing.
- The aab-1 "down" alerts at 10:59:21–26 appear to be late reports of the 10:58:42 reset.

### What to do
1. **Check aab-1 now:** console or crash reason, power, and hardware or hypervisor logs. Replace it if it's faulty.
2. **Fix ospfd on aab-2:** find out why it won't start, restart it, and check it forms neighbours when active.
3. **Don't force a failover to aab-2** until ospfd works. After that, consider keeping aab-1 out of service until the reset cause is fixed.
4. **Consider a preempt delay** so a rebooting aab-1 doesn't take over again immediately.
5. **Watch aab-1 for at least 15–30 minutes** before closing the ticket, and test failover once both gateways are healthy.
6. **Ask the customer** whether they saw problems before 10:57. I found no aab-1 reset earlier in the last 24 hours.

### Separate issues
- **bag-2 (another standby):** its WAN port drops for about 10 s every 45 s without rebooting. Raise this separately with the ISP. baj-2 has similar tunnel alerts that I didn't investigate.
- **aab warnings:** the logs show no free DHCP leases on aab-1, and a full connection-tracking table and 88% full `/var/log` on aab-2. I haven't linked any of these to the resets, but the DHCP one could affect users.

I submitted the diagnosis with confidence 0.8. The main uncertainties are which site the customer means and why aab-1 and ospfd on aab-2 are failing.
