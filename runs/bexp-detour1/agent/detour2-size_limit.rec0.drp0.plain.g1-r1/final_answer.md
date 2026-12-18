<!-- cost_usd=0.3744489 turns=28 duration_ms=53735 -->
I've submitted the diagnosis, but only the line outage is confirmed. The cause of the partial loss is an inference at about 40% confidence.

**Confirmed**
- The access line ce01.custa eth1 to bb03 eth3 (circuit ACC-001, Carrier-A) went down at 00:32:15 UTC. It was still down when the ticket was opened.
- ce01's BGP sessions timed out and then came back at 00:33:17 and 00:33:28. Its traffic now goes over the interlink to ce02 and out ce02's access line to bb04.
- The devices we manage show no problem on that path. Counters on ce01, ce02 and bb01 to bb06 show 0 errors and 0 discards, and all the core links are up.
- Client traffic into ce01 fell from about 1.7 Mbps to about 0.12 Mbps.

**Inferred**
- The pattern is that some traffic passes and much does not, with healthy firewalls. That looks like a size-dependent drop (an MTU black hole) on a hop we don't manage.
- The prime suspect is the ce01 to ce02 interlink. NetBox only records our own ends of it, and those interfaces previously pointed at customer switches (sw1/sw2.custa-s1).
- The two Carrier-A lines may also share a carrier segment, despite the belief that they take different routes.

**What would confirm it**
- Sized don't-fragment pings across the interlink and onward, to find the hop where large packets stop.
- A fault and physical-route query to Carrier-A for ACC-001 and ACC-002.

I couldn't run the pings myself because the device command library has no ping. The optical trail calls also failed with "response truncated". The recommended actions in the submission cover the ping tests, the carrier ticket, the customer switches, and an MTU or MSS clamp on ce01 and ce02 as a workaround.
