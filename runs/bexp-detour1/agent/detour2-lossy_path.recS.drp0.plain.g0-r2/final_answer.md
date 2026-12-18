<!-- cost_usd=0.23254010000000003 turns=22 duration_ms=42698 -->
I've submitted the diagnosis. The link outage is confirmed. The cause of the slow transfers is not.

- **Outage:** ce01.custa eth1 (access line ACC-001 to bb03 eth3) went down at about 00:35Z on 2026-12-16. It was still down when I picked up the ticket. The line had flapped a few minutes earlier. ce01 shows no errors or discards on that port. That points to a carrier or line fault, not a CPE configuration problem.
- **Failover:** ce01's traffic now goes over the interlink through the customer's switches (sw1.custa-s1 and sw2.custa-s1) to ce02, and out ACC-002. That matches the customer's report: small tests work and bulk transfers stall.
- **Likely cause of the stalls:** I suspect an MTU mismatch or a capacity limit in those customer switches. Our CPEs and backbone ports are set to MTU 1600. The switches are customer-owned and not monitored, and their MTU isn't documented. I couldn't test it, because the ping and traceroute commands aren't in the device command library. I put confidence at 0.4.
- **"Different routes" claim:** I couldn't verify it. Both lines are Carrier-A circuits, so they could share a route. NetBox has no circuit terminations or path data, and the optical controller returned nothing for these circuits.

The actions I recommended:
1. Open a ticket with Carrier-A for ACC-001 and ask whether ACC-001 and ACC-002 share a route.
2. Get the MTU and port speed checked on the two customer switches.
3. Test large packets across the interlink.
4. Confirm ACC-002 has enough capacity for both sites.
