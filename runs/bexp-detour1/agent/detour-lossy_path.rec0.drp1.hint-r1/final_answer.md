<!-- cost_usd=0.5620684 turns=53 duration_ms=92264 -->
I've submitted the diagnosis, but I didn't find where the packet loss happens. My confidence is only about 0.4.

**What I confirmed**
- The access line from ce01.custa to bb03 (ACC-001) is down and flapping. IS-IS between ce01 and bb03 dropped at 00:32:15, came back at 00:34:20 and dropped again at 00:35:20. The link-down alarm opened at about 00:35.
- ce01's BGP sessions to bb01 and bb02 dropped with Hold Timer Expired at 00:32:21–27 and recovered at about 00:33.
- The line was still down at 00:37, so the outage is ongoing.
- ce01 now reaches the other custa sites through ce02 and bb04. At bb04 traffic splits equally across two paths to bb06: direct on eth3, and via bb05 on eth2.

**The "different routes" belief looks wrong**
- Both paths to bb06 run over the same optical equipment (oadm02-b and oadm03-b).
- The two core optical services I found, bb06–bb01 and bb02–bb03, also end on the same shelf, REB5-6500-B.

**What I couldn't find**
- Interface errors and discards read 0 on ce01–ce03 and bb01–bb06. The core-link counters I compared matched at both ends within sampling noise.
- The optical controller shows all ports up but gives no alarms or error counters, and its service-trail call failed.
- I had no ping or traceroute command available. I can't say whether the roughly 1-in-6 loss is still happening, or which equal-cost leg drops the packets.

**Next steps (in the diagnosis)**
- Run a continuous ping that tests each equal-cost leg at bb04 separately.
- Check the optical layer for bit-error and FEC counters on those links.
- Open a carrier ticket for ACC-001.

Unrelated: many other CE routers have had BGP sessions down for days. NetBox shows only the 11 Dec ce01–ce02 interlink re-cabling as a recent change.
