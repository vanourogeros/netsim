<!-- cost_usd=0.392477 turns=22 duration_ms=58828 -->
I've submitted the diagnosis, but I'm only about 40% confident in it. The link outage is confirmed. I couldn't find the hop that is causing the slow transfers.

**Confirmed**
- The Carrier-A line ACC-001 (ce01 eth1 to bb03 eth3) dropped at about 00:32:15Z on 16 Dec. It came back for about a minute at 00:34:20 and dropped again at 00:35:20. It was still down at 00:37.
- ce01 lost its BGP sessions to bb01 and bb02 on hold-timer expiry at 00:32 and re-established them at 00:33.
- ce01's traffic now takes the interlink to ce02, then ACC-002 to bb04, then the core to bb06, then ACC-003 to ce03.
- ce01's interlink output toward ce02 is discarding packets (up to about 350/s). The discards rise with the traffic bursts that began around 00:33:40.
- Interface error counters are zero and the interfaces are up on ce01, ce02, ce03 and bb03/bb04/bb06. The Ciena core client ports on bb04, bb05 and bb06 are up, and the optical services returned are up.

**Inferred**
- ACC-001 and ACC-002 are both Carrier-A circuits, so the customer's belief that the lines are diverse may be wrong. Small tests pass and bulk transfers stall, which fits a policer, shaper or MTU black hole on a hop inside Carrier-A's network that we can't see.
- I could not pin down which hop is dropping traffic. No ping or DF-bit test was available through the tools, so I did not test MTU or loss on the failover path.

**Next steps**
- Ask Carrier-A about ACC-001 and whether ACC-001 and ACC-002 share a route or equipment.
- Run DF-bit pings of increasing size, plus a sustained throughput test, across ACC-002 to tell an MTU black hole from policing.
- Clamp MSS on the client ports as a stopgap.
- Check the egress queues and shapers on ce01 and ce02.
