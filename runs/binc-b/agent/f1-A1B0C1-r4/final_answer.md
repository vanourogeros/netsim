<!-- cost_usd=0.3723329 turns=32 duration_ms=52467 -->
The ce01.custa line to bb03 is still down, and the failover path has an MTU mismatch that likely explains the lost large packets. I haven't proven the MTU cause with a live packet test, so my confidence is about 0.5.

- **Primary line:** The ce01 eth1 to bb03 eth3 access line (circuit ACC-001, Carrier-A) dropped at about 11:17:51Z. The IS-IS adjacency went down with it, and the Zabbix problem is still open. The Ciena controller shows the core services I could see as up. It had no object for the access line, so I couldn't check the carrier-side path. I didn't establish whether the fault is on the carrier line or the access port.
- **Failover path:** With eth1 down, ce01's traffic goes through sw1.custa-s1 and sw2.custa-s1 to ce02, then out to bb04. NetBox records MTU 1500 on all four of those switch ports, while the CE interlink and access ports are 1600. Live checks on ce01 eth2, ce02 eth1 and eth2, and several bb04/bb06 core ports match this. The core links are 9100, so the bottleneck is the customer switch pair. That fits the work note: small packets pass and large ones are lost.
- **Different routes:** Both ce01 and ce02 access lines are with Carrier-A, so I couldn't confirm the customer's belief that the two lines take different routes.

**Recommended actions:**
- Raise the MTU on the four customer-switch ports to at least 1600, or lower the CE interlink MTU and clamp TCP MSS to match.
- Finish the large-packet (DF-bit) ping test over the failover path to confirm the 1500 limit.
- Open a ticket with Carrier-A for ACC-001 and ask whether both access lines share a physical route.
- Check the ce01 eth1 and bb03 eth3 port and optics.
- Re-test between the two sites once the MTU is fixed and the line is back.

There are also many unrelated open Zabbix problems on other customers' routers, mostly stale. All the routers restarted their routing daemons at about 11:16:30Z, which looks like environment start-up and not a fault.
