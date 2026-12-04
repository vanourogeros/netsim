<!-- cost_usd=0.8214441000000001 turns=44 duration_ms=98778 -->
## Ticket result: not resolved

The ticket doesn't name a site. I identified it as **aab** (LAN 172.16.3.0/24) from the telemetry, so please confirm that with the customer.

### What happened (times UTC, approximate)

| Primary aab-1 rebooted (back up) | Standby aab-2 took over | aab-1 took mastership back | Standby routing during takeover |
|---|---|---|---|
| 10:57:22 | 10:57:11 | 10:57:27 | Working (26 OSPF neighbors) |
| 10:58:02 | 10:57:51 | 10:58:07 | Working (26 OSPF neighbors) |
| 10:58:42 | 10:58:31 | 10:58:47 | **Failed: no neighbors** |

- **Primary gateway:** aab-1 rebooted three times, 40 seconds apart. The keepalived leftover-pid-file messages on boot suggest unclean stops, but I found no cause in the logs. Its internet line shows no sign of being at fault.
- **Standby gateway:** the OSPF routing daemon (`ospfd`) on aab-2 died at 10:58:13, and restarts at 10:58:18 and 10:59:23 failed. During the third takeover the site therefore had no overlay routing, from about 10:58:27 to 10:58:50.

### State at 10:59:38
- **aab-1:** it is master with all 26 neighbors up, but only 55 seconds after its last reboot. That is too soon to call it stable.
- **aab-2:** `ospfd` is still down, so **there is no working backup**. If aab-1 fails again, the site will probably lose its overlay connectivity.

### What to do
1. **Fix `ospfd` on aab-2 first.** Find out why it crashed and won't start, restart it, and verify it with a controlled failover.
2. **Find the cause of the aab-1 reboots.** Check console or hypervisor logs, power, watchdog and crash dumps, and replace the hardware if it's faulty.
3. **Then consider making aab-2 master** and stopping aab-1 from taking mastership back until the reboots are explained. Don't do this while aab-2's `ospfd` is down.
4. **Keep the ticket open** and watch aab-1 for at least 30–60 minutes.
5. **Ask the customer when the interruptions occurred.** The metrics I checked start around 10:56, so I can't confirm anything earlier today.

### Caveats
- A "host down" alert for aab-1 at 10:59:26 conflicts with its live data, which shows it up. I think the alert is just delayed, but I haven't confirmed that.
- DHCP "no free leases" messages on the aab gateways aren't shown to cause this, but the address pools are worth checking.

I submitted the diagnosis with confidence 0.85. I made no changes to any device.
