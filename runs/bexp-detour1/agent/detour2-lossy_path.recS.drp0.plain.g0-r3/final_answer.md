<!-- cost_usd=0.3828639 turns=28 duration_ms=61595 -->
I've submitted the diagnosis. Confidence is about 0.5, because I couldn't test the failover path end to end.

- **What's wrong:** The Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) is flapping. Zabbix shows repeated link bounces from about 00:30:58, and the line has been down since about 00:35:23. The IS-IS adjacency to bb03 came up at 00:34:20 and dropped again at 00:35:20. I found no errors or discards on the core links, and the optical controller shows its services up. So the fault looks like it is on the carrier access line.
- **Why failover is poor:** ce01 now sends traffic through its interlink to ce02. NetBox changes made on 2026-12-18 show that interlink runs through two customer-owned 1G switches, sw1 and sw2. We don't manage or monitor them, and the documentation had it as a direct 10G link. Small tests passing while large transfers stall points to an MTU or speed limit on those switches. That is a hypothesis, because I couldn't test it. The ce01 interface itself shows MTU 1600.
- **Not diverse:** ACC-001 and ACC-002 are both Carrier-A lines, and I didn't check their physical routing. Traffic is also lopsided: ce02 eth1 receives about 15 kbps while sending about 1.8 Mbps.
- **Still ongoing:** The problem is still present at 00:37 UTC on 2026-12-16.

Recommended next steps:
- Open a ticket with Carrier-A for ACC-001 and ask whether the two lines share a route.
- Check the optics on ce01 eth1 and bb03 eth3.
- Ask the customer to check MTU and speed on sw1 and sw2, and test the interlink with a large don't-fragment ping between ce01 and ce02.
- Shut or dampen the flapping line so routing settles on the ce02 path.
- Correct the NetBox record of the interlink.

I also noted many unrelated CE BGP peers down in Zabbix, some for days, and a daemon restart on ce01, ce02, bb03 and bb06 at about 00:30:54. I didn't trace the restart cause. The log store only starts at about 00:30, so I couldn't see earlier history.
