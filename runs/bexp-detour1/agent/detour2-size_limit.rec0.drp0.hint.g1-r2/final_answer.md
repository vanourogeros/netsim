<!-- cost_usd=0.24506029999999998 turns=21 duration_ms=40935 -->
I've submitted the diagnosis. The cause of the failover problem is not confirmed, and my confidence in it is only 0.4.

**Confirmed**
- The Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32:15 UTC on 2026-12-16.
- The IS-IS adjacency dropped on both ends. The BGP sessions from ce01 to bb01 and bb02 then timed out and came back up at 00:33:17 and 00:33:28.
- The ce01 to ce02 interlink and ce02's uplink to bb04 (ACC-002, also Carrier-A) are up. They show no errors or discards.
- ce01 eth1 was still down at 00:34 with no traffic, so the outage is probably still ongoing.

**Inferred, not verified**
- Small packets pass and large ones fail, which points to an MTU or fragmentation problem on the failover path. NetBox shows MTU 1600 on all custa ports, but that only describes our own devices.
- The leading suspect is ACC-002, which runs through Carrier-A's equipment. Both lines are from the same carrier, so the customer's belief that they take different routes may be wrong.
- The ce01 to ce02 interlink is documented as a direct cable, but that record was only created on 2026-12-18. I can't rule it out as a hidden hop.

I couldn't run a ping or MTU test, because no ping command was available. I also found no optical (Ciena) service for the custa lines.

**What to do next**
- Run a DF-bit ping sweep at stepped sizes from ce01 to ce03 and from ce02 to bb04. This should show the size where traffic starts failing.
- Repeat the test with and without the interlink in the path.
- Ask Carrier-A about the ACC-001 outage and the real MTU on ACC-002. Also ask whether the two lines share a route.
- As a stopgap, clamp the MSS or lower the MTU on the failover path.
