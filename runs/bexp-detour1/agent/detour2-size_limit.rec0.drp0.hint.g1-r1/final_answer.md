<!-- cost_usd=0.33110700000000004 turns=28 duration_ms=55941 -->
I submitted the diagnosis. The cause is not confirmed, so my confidence is only about 0.45.

- **Confirmed:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32:15Z on 2026-12-16. Both ends logged IS-IS adjacency loss, and ce01 then re-established BGP through ce02. Traffic between the sites now runs ce01 → ce02 → bb04 → core → bb06 → ce03. Every interface on that path is up with zero errors and zero discards, and the MTUs on our devices are consistent (1600 on access lines, 9100 on the core).
- **Inferred:** Small packets pass and large ones fail while everything shows up and clean. That points to an MTU or fragmentation black hole on a hop we can't see. The likely suspects are the Carrier-A access lines ACC-002 and ACC-003, or the bb04–bb06 core link, which runs through Ciena optical gear.
- **Test to confirm:** Send DF-bit pings of increasing size on each hop (ce01 to ce02, ce02 to bb04, bb04 to bb06, bb06 to ce03). The hop where the limit drops below 1500 bytes is the faulty one. The device command library has no ping, so these have to be run from the CPEs or a test host.
- **Still ongoing:** At 00:34Z ACC-001 was still down and I saw no recovery. The Ciena controller reported the optical services as up, and my service-trail lookups failed ("response truncated").

The engineer on duty should ask Carrier-A about the ACC-001 outage and the MTU of ACC-002 and ACC-003. They should also ask whether ACC-001 and ACC-002 share any path, since the customer believed the two lines were diverse.
