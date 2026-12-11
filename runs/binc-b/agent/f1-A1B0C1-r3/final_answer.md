<!-- cost_usd=0.113315 turns=10 duration_ms=24003 -->
I submitted the diagnosis. The cause is most likely a carrier line outage plus an MTU mismatch on the failover path. I didn't confirm the MTU with live reads or a size-sweep ping.

- **Outage:** The access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 11:17:51 UTC. The IS-IS adjacency between bb03 and ce01 dropped, and bb03 logged "Network is down" on eth3. The Zabbix problems for both ends are still open, so the line is still down. I found nothing in the logs about why it failed.
- **Partial failover:** With ACC-001 down, ce01's traffic has to cross ce01, then sw1.custa-s1 and sw2.custa-s1, then ce02, and leave over ACC-002. NetBox documents the CPE and backbone ports at MTU 1600 and every port on the two customer switches at 1500. That would explain small packets passing and larger ones being lost. The two lines also aren't independent, because failover depends on the customer's switches.
- **Other alarms:** Many older BGP-down and link-down problems are open for other CPEs. I didn't investigate them, and they look unrelated.

Next steps:
1. Escalate the outage to Carrier-A.
2. Finish the DF-bit ping size test.
3. Ask the customer to raise the MTU on sw1 and sw2 to at least 1600. If they can't, lower the MTU on the ce01 and ce02 eth2 interlink ports to 1500.
4. Enable TCP MSS clamping on the CPEs as a temporary measure.
5. Re-test large packets once ACC-001 is back.

I put my confidence at 0.65.
