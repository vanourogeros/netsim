<!-- cost_usd=0.7241593000000001 turns=44 duration_ms=78542 -->
## Ticket summary: site aab, still at risk

The ticket doesn't name a site. I identified **aab** from the telemetry, so please confirm that with the customer.

**Current state (10:59:38 UTC):** service is up, but it's too early to call it fixed. The primary gateway, aab-1, had been up only about 55 s since its last reboot. The standby, aab-2, is still broken.

**What happened**
- **aab-1 rebooted three times**, at about 10:57:22, 10:58:02 and 10:58:42. Before the first one it had about 40 days of uptime.
- **Each reboot moved the gateway role twice:** aab-2 took over, then aab-1 took it back a few seconds after booting. These match the short interruptions users reported.
- **The routing process (`ospfd`) on aab-2 died at 10:58:13**, and automatic restarts at 10:58:18 and 10:59:23 failed. The next retry was due in 105 s.
- **The third failover was the worst:** from 10:58:31 to 10:58:47, aab-2 was active with no OSPF routes, so the site had no overlay routing.

**Not known:** why aab-1 is rebooting, or why `ospfd` crashed on aab-2. I saw no shutdown messages before the reboots, which suggests unclean restarts such as power, a crash or a watchdog. CPU and memory readings were flat.

**What to do now**
1. **Fix `ospfd` on aab-2 first.** Check for a stale pid file or socket (the restart script reports "pid 33 not running"), and check FRR logs and core dumps. If aab-1 reboots again before this is fixed, the site loses overlay routing while it's down.
2. **Investigate aab-1:** console or hypervisor logs, power, watchdog or crash dumps, and recent changes. Replace hardware or the power supply if the evidence points there.
3. **Once aab-2 is healthy,** consider making it the active gateway, or turning off preemption, until aab-1 is proven stable.
4. **Keep the ticket open:** monitor for several hours and run a controlled failover test.

**Separate items to check:** there are open tunnel-down alerts for the bag-2, baj-2 and bak-2 standby gateways. aab-2 also logs a full connection-tracking table, lost link probes and a nearly full `/var/log`. I didn't link any of these to this fault.

I submitted the diagnosis with confidence 0.82.
