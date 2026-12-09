<!-- cost_usd=0.4377199 turns=25 duration_ms=41263 -->
I've submitted the diagnosis, with moderate confidence (0.55). The cause of the outage is not established, and I couldn't confirm the customer's "much traffic doesn't pass" symptom.

- **What's down:** Access line ACC-001 (ce01.custa eth1 to bb14 eth3, Carrier-A) went down at about 19:00:15Z. ce01 logged the IS-IS adjacency to bb14 going down, and bb14 logged "Network is down" on eth3 at the same instant. The line was still down at 19:02.
- **Failover:** ce01 now routes everything over the ce01–ce02 interlink (metric 500) and ACC-002/bb21. IS-IS and BGP are up, and I saw no interface errors.
- **Single path:** Both CE routers now depend on that one remaining line. The interlink and bb21 eth5 showed some tx drops and backlog under 20–27 Mbps bursts, so congestion on that single path is a possible source of the partial loss.
- **Path diversity:** NetBox has no circuit terminations or cables for ACC-001 or ACC-002. I could not check whether the two lines really take different routes, so a shared-path cause can't be ruled out.
- **Monitoring:** No alert fired for any of this.

Recommended next steps are to open a Carrier-A ticket for ACC-001 and check the bb14 eth3 port. Then ask the customer for specific failing flows and test the interlink with large don't-fragment pings, since it has `no isis hello padding` and `lsp-mtu 1400`. Finally, document the circuit terminations in NetBox.
