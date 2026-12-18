<!-- cost_usd=0.2706554 turns=22 duration_ms=51876 -->
I've submitted the diagnosis. The cause of the loss is not confirmed, and I'm about 40% confident in my best guess.

**Confirmed**
- The ce01 to bb03 access line (ACC-001, Carrier-A) went down at about 00:32 UTC on 2026-12-16 and is still down.
- ce01 now reaches the backbone through ce02 and its own access line to bb04.
- Our routers show no errors, discards or down interfaces on that path.

**Inferred, not proven**
- Pings lose about 1 in 6 packets at every size, so this looks like random loss on one hop and not an MTU problem.
- The best suspect is the bb04 to bb05 link, which runs through the Ciena optical transport (CORE-004). The controller reports it up but gave no error or performance data.
- The ce02 to bb04 access line is the alternative suspect. It is Carrier-A equipment, the same carrier as the line that just failed, and NetBox shows all three access lines with Carrier-A. That puts the customer's "different routes" belief in doubt.

**What to do next**
1. Ping each hop separately with fixed packet sizes and at least 200 packets. The first hop that shows about 16% loss is the culprit. The hops are ce01 to ce02, ce02 to bb04, bb04 to bb05, and bb05 onward.
2. Pull optical performance data (errors, power) for CORE-004.
3. Open a ticket with Carrier-A for the ACC-001 outage and ask whether ACC-001 and ACC-002 share a duct or node.
4. Once the lossy hop is known, steer traffic away from it, for example by raising the IS-IS metric on bb04 eth2.

I could not run device commands, because the command library was too broad to search. I also did not get a trail for CORE-004 from the optical controller (the request failed).
