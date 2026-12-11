<!-- cost_usd=0.1538097 turns=15 duration_ms=28423 -->
I've submitted the diagnosis. The cause is probably an MTU mismatch on the failover path, but I didn't confirm it with a live test, so confidence is only moderate (0.55).

- **Outage:** The access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 11:17 UTC today. Zabbix shows both ends down with no recovery, so the outage is still open.
- **Failover path:** Traffic from ce01 now goes through the customer's own switches (sw1.custa-s1, then sw2.custa-s1) to ce02, then out over ACC-002. NetBox records the CE and backbone ports on that path at MTU 1600 but the switch interlinks at 1500. Frames over 1500 bytes would be dropped there, which fits the engineer's test (small packets pass, large ones are lost).
- **What I couldn't check:**
  - **Live MTU:** I didn't run a large-packet ping, and the customer switches aren't managed or monitored by us.
  - **Diversity:** The "different routes" claim is unverified. Both lines are Carrier-A circuits, and the Ciena controller has no services matching custa.
  - **Logs:** The log store only covers about 3 minutes, which is just FRR restart noise.
- **Next steps:**
  - Run a don't-fragment ping with increasing sizes from ce01 to ce02 and ce03 to find where the MTU drops.
  - Ask the customer to raise the switch MTUs to at least 1600, or lower the MTU or MSS on the CEs.
  - Open a ticket with Carrier-A for the ACC-001 outage and ask whether ACC-001 and ACC-002 share a physical route.
- **Unrelated:** Several other CE BGP sessions and access links have been down for days or weeks. They aren't part of this ticket.
