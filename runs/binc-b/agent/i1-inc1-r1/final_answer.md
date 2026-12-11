<!-- cost_usd=0.3016703 turns=30 duration_ms=49653 -->
ce03.custa is still down: its BGP sessions to both route reflectors (bb01 and bb02) dropped at 11:21:14 and haven't come back. They're stuck in the Connect state with no routes received, so the customer site has no routes. The likely cause is an MTU mismatch on its access line, and I've submitted that as the diagnosis (confidence 0.85).

**What's wrong:** On access circuit ACC-003, bb06's port eth4 is set to MTU 1400. ce03's eth1 is at 1600, and NetBox says bb06 eth4 should also be 1600.

**Timeline (UTC):**
- **11:16:32:** the whole network came up. All BGP sessions dropped briefly and were back by about 11:17, ce03's included. ce03 then carried normal traffic, up to about 64 Mbps.
- **11:20:56:** bb06 eth4 went down and came back up, which fits someone changing that port. ce03's side didn't log this.
- **From 11:20:59:** bb06 eth4 started discarding inbound packets: a burst of 56 per second, then a steady 0.4–0.6 per second, which is still going. That fits full-size packets from ce03 being dropped.
- **11:21:14:** BGP gave up on both ends ("Hold Timer Expired"), on ce03 and on bb01/bb02.

Small packets still get through, so the link, IS-IS, LDP and the monitoring ping all look healthy. Full-size packets are dropped, which stalls the BGP sessions. ce03's traffic is down to about 7 kbps. ce01, ce02, ce04 and ce05 recovered normally after 11:16, so only ce03 is affected.

I couldn't confirm the change from logs, because the log store isn't working: every query fails with "Unknown table". The causal link from the MTU to the BGP drop is an inference from the timing and the discards.

**Actions:**
1. Set bb06 eth4 back to MTU 1600, then check that ce03's sessions to bb01 and bb02 come up and receive routes.
2. Find out who changed bb06 eth4 at about 11:20:56; the ticket says no maintenance was known.
3. Get the log store fixed so the change can be confirmed in bb06's logs.

The other open alarms on various orgXXX CPEs are weeks to months old and have nothing to do with this ticket.
