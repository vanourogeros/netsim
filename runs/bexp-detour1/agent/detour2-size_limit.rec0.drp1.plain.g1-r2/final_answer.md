<!-- cost_usd=0.3375175 turns=28 duration_ms=67594 -->
I've submitted the diagnosis. The cause is only partly confirmed, and I put confidence at 0.45.

**Confirmed**
- The ce01 access line (ACC-001, ce01 eth1 to bb03 eth3) went down at about 00:32:15Z. It was still down when I stopped checking, at 00:34Z.
- ce01's BGP sessions dropped. They came back at 00:33:17 and 00:33:28 over the ce02 interlink.
- bb04 now reaches bb06 over two equal-cost paths: one via bb05 and one direct via eth3.
- I found no errors, discards or MTU mismatches on the interfaces I checked. The optical controller shows the core ports as up.

**Inferred**
- "Some traffic passes, much doesn't" fits one of those equal-cost paths silently dropping packets. The most likely place is the bb04 to bb05 leg, which crosses optical equipment I can't see into. A second possibility is that the two access lines share a route at the carrier.
- Each access port is receiving about 1.1 to 2.2 Mbps but sending only about 31 to 77 kbps. That fits ongoing loss, but I can't tell which direction is failing.

**Not done**
- I didn't run size-varied or multi-flow pings to confirm the black-hole.

**Next steps**
1. Open a fault with Carrier-A for ACC-001. Ask whether ACC-001 and ACC-002 really take different routes.
2. Ping from ce02 to ce03 with the DF bit set at several sizes and with different flows, over both bb04 paths.
3. Check the optical ports and transport MTU on the bb04 to bb05 leg.
4. Find out why the routing daemons restarted on ce01, ce02, bb03 and bb06 at 00:30:54Z, just before the outage.
