<!-- cost_usd=0.9322487999999999 turns=45 duration_ms=91096 -->
**Ticket: "Network interruptions today"**

The ticket names no site. I attribute it to **site aab**, where the active gateway failed repeatedly, so please confirm that with the customer.

**What happened (UTC)**
- **aab-1 (primary) rebooted three times**, coming back at about 10:57:22, 10:58:02 and 10:58:42. Nothing in its logs shows an orderly shutdown, and the cause isn't visible in telemetry.
- **Each reboot moved the gateway role twice.** aab-2 took over, then aab-1 took it back about 16 s after aab-2 had become master.
- **OSPF on aab-2 (standby) crashed at 10:58:13**, and restarts failed at 10:58:18 and 10:59:23. During the third failover (about 10:58:31–47), aab-2 held the gateway address with no overlay routing. That was probably the worst interruption.

**Is it still ongoing?**
- **Users:** it looks OK for now. aab-1 is master with 26 OSPF neighbours fully up, but it had only been up for 55 s when I checked. Earlier runs lasted about 40 s, so I wouldn't call it fixed yet.
- **Redundancy:** it is still broken. aab-2's OSPF daemon is down, so another aab-1 failure would cut the site's overlay routing.

**What to do**
1. Collect crash data on aab-2, then restore OSPF. watchfrr was due to retry about 105 s after my check.
2. Find out why aab-1 is rebooting (reset reason, console logs, power, hardware, any site work), and escalate for replacement or an on-site visit if it stays unexplained.
3. Monitor for at least 30–60 minutes before telling the customer it's resolved.
4. Once aab-2 is healthy, consider making it preferred master until aab-1 is cleared, and add a preempt delay on aab-1. Then run a controlled failover test.

**Separate follow-ups**
- The ISP links on standby gateways bag-2 and baj-2 are dropping periodically, and bak-2's has continuous queue drops.
- aab also logs DHCP "no free leases" and aab-2 logs a full connection-tracking table. I didn't investigate either.
- Tunnel-down and host-down alerts for aab-1 around 10:59:21–26 don't match any new reboot. My reading is that they trail the 10:58 event by about 40 s, but check them while monitoring.

I submitted the diagnosis with confidence 0.82.
