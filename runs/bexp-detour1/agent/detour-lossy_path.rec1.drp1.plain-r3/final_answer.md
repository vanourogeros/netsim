<!-- cost_usd=0.20608589999999996 turns=19 duration_ms=34224 -->
The ce01.custa access line (ACC-001, eth1 to bb03 eth3) went down at about 00:35:20Z. It is still down. I couldn't confirm why it failed, and I couldn't confirm whether the two lines share a route.

- **What dropped:** The IS-IS adjacency between bb03 and ce01 went down, and Zabbix raised link-down on both ends. ce01 eth1 shows 0 bps in each direction. ce01's BGP sessions to bb01 and bb02 stayed up.
- **Why failover is incomplete:** ce01's traffic now hairpins over the ce01–ce02 interlink (eth2) and out ACC-002 to bb04. In NetBox that interlink runs through the customer-owned switches sw1 and sw2, whose ports are MTU 1500. Our CE and backbone interfaces are MTU 1600. That fits the symptoms: large packets are dropped or fragmented while small tests pass. ce01 eth2 shows 28–49 outbound discards per second.
- **Confidence:** Moderate. The MTU cause is inferred from NetBox data and the discards. I haven't tested it end to end with large pings. I couldn't run interface commands on ce01 because the command library only lists templates.
- **Gaps:** Ciena returned no service for ACC-001 or ACC-002, so I couldn't check the physical route. The customer's belief that the lines take different routes is unverified.

Recommended next steps:
1. Open a fault with Carrier-A for ACC-001 and ask whether it shares a duct or fibre with ACC-002.
2. Ask the customer to raise the sw1/sw2 port MTU to at least 1600, or lower the MTU or TCP MSS on the interlink. Confirm with a large don't-fragment ping.
3. Restore ACC-001 and check that IS-IS and BGP on ce01 move back to bb03.

Unrelated to this ticket, many other CE BGP peers show as down in Zabbix, some for a long time. The FRR daemons also restarted at about 00:30:54 on ce01, ce02, bb06 and ce05.custb.
