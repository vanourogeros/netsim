<!-- cost_usd=0.3804878 turns=22 duration_ms=43001 -->
I've submitted the diagnosis, but I only found the trigger, not why much of the traffic is failing. My confidence is low (0.4).

**What I found:**
- **Trigger:** the access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 17:44:30Z. bb03 reports eth3 down, and the IS-IS adjacency dropped on both ends. ce01's BGP sessions to bb01 and bb02 then timed out.
- **Failover:** BGP re-established at 17:45:45 over the ce01-ce02 interlink, so site custa-s1 now runs on ce02's line plus the interlink. ACC-001 is still down as of 17:46:30.
- **Lines not diverse:** ACC-001 and ACC-002 land on adjacent backbone nodes bb03 and bb04, and traffic then shares the same core links onward. That contradicts the customer's belief that the two lines take different routes.
- **Backlog:** that shared path is now loaded at about 15–30 Mbps. Backlog is building (up to about 15 KB) on bb03, bb04 and bb05 interfaces, but I saw no drops.
- **Interlink drops:** ce01 eth2 shows small drops (about 15 per interval).

**What's still open:**
- **Interlink MTU:** the interlink is configured with "no isis hello padding", which could hide a large-frame or MTU problem, but I couldn't confirm it. The switches sw1/sw2 aren't in the inventory, so I couldn't inspect them.
- **Cause of the loss:** I found no specific cause for "much of the traffic does not pass". The two most likely candidates are the interlink MTU issue and the shared congested core path.

**Recommended next steps:**
1. Ask Carrier-A about ACC-001 and check the physical layer.
2. Run large-packet pings with DF set across the interlink and switches.
3. Check CORE-002 and CORE-003 for congestion and review the path diversity.
4. Add a monitoring alert for this kind of outage, since none fired.
