<!-- cost_usd=0.3339430000000001 turns=26 duration_ms=47062 -->
I've submitted the diagnosis, with low confidence (0.4). I did not find the cause of the partial failover.

- **What failed:** the Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at 11:17:51 UTC. The IS-IS adjacency dropped on both ends, and bb03 logged "Network is down" on eth3. There's no sign of a configuration change.
- **Current state:** the line is still down. ce02 (via bb04) and ce03 (via bb06) are up, but traffic that used ce01 now has to cross the customer's interlinks and switches.
- **Possible shared route:** at 11:19:13 another customer's line on bb06 (ce047.org029, eth128) also dropped, and ce03's carrier line lands on bb06. If the carrier lines share a fibre or duct, that would explain why the "different routes" turned out not to be independent. I haven't confirmed it.
- **Gaps:**
  - The optical controller returned nothing for these circuits.
  - The device command library had no usable IS-IS or route commands for ce01, ce02 or ce03.
  - I couldn't see which flows are being dropped.

Next steps for you:
1. Open a fault with Carrier-A for ACC-001. Ask for the physical route of the line and whether any duct or span is shared with ACC-002 or ACC-003.
2. Check IS-IS, BGP and routing on ce01, ce02, ce03 and the backbone routers for blackholing or asymmetric paths after the failover.
3. Check whether the ce047 outage on bb06 has the same cause.
