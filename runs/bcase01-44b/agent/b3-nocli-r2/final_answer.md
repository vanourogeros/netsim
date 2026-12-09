<!-- cost_usd=0.6018652999999999 turns=32 duration_ms=60337 -->
I've submitted the diagnosis, but I couldn't fully explain the customer's partial loss, so my confidence is only about 0.5.

- **Cause:** ce01.custa's carrier line to bb14 (circuit ACC-001, Carrier-A, ce01 eth1 to bb14 eth3) went down at about 19:14:59Z. Both ends logged the IS-IS adjacency dropping because the circuit was brought down. The interface counters show no errors beforehand, which looks like loss of carrier. No monitoring alert fired. The line is still down.
- **Failover:** ce01 moved onto the backup path through the interlink to ce02 and out ce02's line to bb21. Flows show site-to-site traffic from ce01's LAN to ce03's LAN (172.20.2.0/24) crossing that path and TCP data returning, so failover partly works. The BGP and LDP sessions stayed up.
- **Partial loss:**
  - ce01 eth2 and ce02 show small bursts of drops and backlog.
  - The interlink is set up as a high-metric backup with IS-IS hello padding off, which can hide an MTU mismatch.
  - ce01 has one IS-IS route in the RIB that isn't in the FIB (169 vs 168).
  - I did not confirm any of these as the cause.
- **Diversity:** NetBox lists both of the customer's access lines (ACC-001 and ACC-002) as Carrier-A, so the "different routes" assumption is unverified and they may share fate.
- **Other findings:** There was a daemon restart on all devices around 19:13, shortly before the failure. ce02 eth3 (172.21.1.0/24) is idle, and I saw no flows to or from that prefix. Neither of these is the cause of this ticket.

Recommended next steps:
1. Open a ticket with Carrier-A for ACC-001.
2. Check the bb14 eth3 and ce01 eth1 optics and cabling.
3. Run large-packet don't-fragment pings between the sites to test MTU.
4. Check queue drops on the interlink and ce02's line.
5. Ask Carrier-A whether ACC-001 and ACC-002 share a path.
6. Add an alert for access-line down.
