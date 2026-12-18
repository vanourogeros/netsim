<!-- cost_usd=0.2282921 turns=18 duration_ms=47468 -->
I've submitted the diagnosis. Here is the short version for the engineer on duty.

**What is confirmed**
- Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down around 00:32–00:35 on 2026-12-16. It was still down when the ticket was opened.
- ce01 lost both BGP sessions with "Hold Timer Expired" at 00:32:21. The IS-IS adjacency to bb03 flapped before going down.
- Traffic now runs over the ce01 to ce02 interlink and out ce02's access line (ACC-002) to bb04. The BGP, IS-IS and LDP sessions on that path are up, with no interface errors or discards.

**What is not confirmed**
- I don't know why large transfers stall while small tests work. That pattern fits a hop on the failover path that drops or black-holes large packets. An MTU mismatch is one candidate. Another is a shared carrier segment, since both lines are from Carrier-A and the customer thought they were diverse.
- A weak hint: ce02 eth1 was receiving about 15 kbps, down from about 4.4 Mbps earlier, while still sending about 1.8 Mbps.
- I couldn't run ping or MTU tests on the routers. I also couldn't map the circuits in the optical controller, so I have no optical-layer evidence. My confidence is about 0.4.

**What to do next**
1. Open a fault with Carrier-A for ACC-001. Ask for the route of both lines and whether they share a duct or aggregation node.
2. Run don't-fragment ping sweeps (1400, 1500 and 1572 bytes) from ce01 to ce02 over the interlink, and from ce02 to ce03 over ACC-002 and the backbone. This would confirm or rule out a large-packet drop.
3. Check counters on ce02 eth1, bb04 eth4 and the interlink. Also check the Ciena services behind both lines once they can be mapped.

The other open Zabbix problems involve different customers and aren't related to this ticket.
