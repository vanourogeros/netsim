<!-- cost_usd=0.43705830000000007 turns=21 duration_ms=46850 -->
The slow, stalling transfers are caused by silent packet loss on the backbone link from bb02 to bb03 (bb02 interface eth2, "core to bb03"), in bb02's sending direction. It is still happening.

- **Evidence:** bb02 eth2 dropped no outbound packets from 11:16 to 11:26 UTC, even with bursts above 20 Mbps. From about 11:26:09 it has dropped about 1–2 packets/s when idle and 170–250 packets/s under load. The last poll, 2 s before the ticket was picked up, showed 222/s. That loss is on only a few Mbps, far below the 10G port speed, so it isn't congestion.
- **Ruled out:** the link has no errors and no flaps, and both ends use the same MTU (9100). No other backbone or customer-facing link shows drops. All BGP and IS-IS sessions are up, which is why nothing alarmed.
- **Customers affected:** this link carries traffic between custa and custb sites, mainly ce05.custb (on bb02) and ce01.custa (on bb03), about 21 Mbps right now. Loss in one direction of a transfer matches what they report.
- **Likely cause (not confirmed):** loss with this little traffic looks like a rate limiter or loss setting on bb02 eth2's outbound queue. The command that would show bb02's queue settings timed out, so I couldn't check that.

What to do:
1. Check and fix the outbound queue settings on bb02 eth2, and find out what changed around 11:26 UTC.
2. As a stopgap, move traffic off bb02–bb03 by raising its IS-IS cost; the path via bb04/bb05/bb06 can carry it.
3. Confirm the drop counter on bb02 eth2 is back to 0, and test transfers between the two sites.
4. Add a Zabbix alarm on interface drop rate so this doesn't go unnoticed again.

Not related to this ticket: a few short BGP/IS-IS flaps between 11:17 and 11:26 all recovered. The many open Zabbix problems for other customer routers are days or weeks old and should be cleaned up.
