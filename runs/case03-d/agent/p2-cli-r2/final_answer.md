<!-- cost_usd=0.3557409 turns=42 duration_ms=64421 -->
## Ticket: aab-2 became VRRP master (`HA:VRRP:SEC:MASTER`)

**Site aab still has a problem as of 09:27:30Z.** aab-1 is master again, but it isn't forwarding any OSPF routes, so the site has effectively lost connectivity to the other sites. The standby can't cover for it.

### What happened
1. **Cause of the ticket: aab-1 restarted three times**, at about 09:25:12, 09:25:52 and 09:26:32. aab-2 took over each time and handed back when aab-1 returned. The ticket matches the third takeover (09:26:24–09:26:39). The logs show no clean shutdown, and I couldn't find why it restarted.
2. **Current outage: a route filter on aab-1.** `ip protocol ospf route-map RM-OSPF-IN`, with `route-map RM-OSPF-IN deny 10`, blocks every OSPF route from the forwarding table (21 learned, 0 installed).
   - Installed routes dropped to zero between 09:26:51 and 09:26:56, and LAN traffic fell to background levels.
   - Tunnels and the ISP line show as up, so the box can look healthy.
   - The filter is also in the **central intended config**. I don't know who added it or when.
3. **No working standby: `ospfd` on aab-2 has been down since 09:26:05.** Restarts failed at 09:26:11 and 09:27:15 on a stale process ID, so the third takeover had no overlay routes.

### What to do, in order
1. Remove the route-map and the `ip protocol ospf` line from aab-1 **and** from the central config, so it isn't pushed back. Then check that host3 can reach the other sites.
2. Recover `ospfd` on aab-2 while it's still backup, saving any crash data first. Don't fail over to it before that.
3. Investigate aab-1's restarts (console, hypervisor, power, kernel and watchdog logs). It had been up 58 s at the snapshot, compared with about 40 s in earlier cycles, so it's too early to call it stable. Consider a preempt delay in the meantime.
4. Check change history for who added `RM-OSPF-IN`.

I submitted the diagnosis with confidence 0.85. I made no changes to any device.
