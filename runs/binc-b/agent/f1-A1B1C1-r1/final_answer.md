<!-- cost_usd=0.3578008 turns=38 duration_ms=62006 -->
I've submitted the diagnosis, with confidence at 0.5. The line outage is confirmed, but the MTU cause is an inference I couldn't test.

- **Outage (confirmed):** The Carrier-A line ACC-001 between ce01.custa eth1 and bb03 eth3 dropped at about 11:17:51Z. The IS-IS adjacency fell with it, and Zabbix shows both ends in a link-down problem. It was still down at 11:19:41Z, so the problem is ongoing.
- **Failover MTU (likely, unproven):** I found no MTU fault on any router I checked. Live MTU is 1600 on the access ports and interlinks, and 9100 on the bb04 and bb03 core links. NetBox documents the ce01–ce02 interlink as running through the customer switches sw1.custa-s1 and sw2.custa-s1, which are 1500 MTU. That would explain small packets passing and large ones being lost. I haven't confirmed it with a live test. The live ce01 and ce02 interlink descriptions say the link is direct between the two CEs, so NetBox and the devices disagree.
- **Line diversity (unconfirmed):** I couldn't verify that the two lines take different routes. The optical controller has no records for the custa lines, and its service-trail calls failed.
- **Next steps:**
  - Open a fault with Carrier-A for ACC-001.
  - Run DF-bit pings at increasing sizes over the failover path to find where the MTU drops.
  - Check or raise the MTU on the customer switches.
  - Reconcile NetBox with the live interlink.
