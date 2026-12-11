<!-- cost_usd=0.36039190000000004 turns=20 duration_ms=42921 -->
I've submitted the diagnosis. The backbone is dropping traffic leaving **bb02** on its core link to **bb03** (eth2), and it is still happening.

**What's wrong**
- From 11:26:09Z, bb02 eth2 started discarding outbound packets: 1, then 2.6, then peaks of 249 and 172 per second, and 222 per second at 11:27:34. Before that it had none.
- Traffic from bb02 to bb03 is now capped at about 1–8 Mbps. A few minutes earlier it reached 19.7 Mbps with no loss.
- The other direction, from bb03 to bb02, is unaffected at about 21 Mbps.
- The link stayed up: no flaps, no IS-IS or BGP changes, no interface errors, and MTU is 9100 on both ends.
- No other core link and no customer access port shows discards.

This fits an egress rate limit or deliberate packet loss on bb02 eth2 starting around 11:26Z. Dropping traffic in one direction makes transfers through bb02–bb03 slow and stall. Transfers likely affected are custb ce05 (on bb02) to ce04, and custa flows starting at ce01 (on bb03). No alarm fired because Zabbix has no trigger for discards.

**Not confirmed:** I don't know exactly what is dropping the packets. The class-of-service query on bb02 timed out, and the interface output doesn't show any queueing setting.

**Next steps**
1. Inspect the egress QoS, shaping or queueing settings on bb02 eth2 and remove anything added around 11:26Z. Check change records for work on bb02 at that time.
2. If it can't be fixed quickly, raise the IS-IS metric on the bb02–bb03 link or take it out of service so traffic goes another way.
3. Afterwards, test between the customer sites over that link and check that discards are back to 0.
4. Add an alarm for sustained outbound discards on core links.

The many older CE BGP and access-link problems that are still open, and the short flaps between 11:17 and 11:26Z that all recovered, are not related to this ticket.
