<!-- cost_usd=0.3189585 turns=38 duration_ms=70569 -->
I've submitted the diagnosis, but I couldn't confirm what is causing the slow transfers. My confidence is about 0.4.

**What I confirmed**
- **Access line:** the ce01.custa access line (ACC-001, eth1 to bb03) went down at about 00:35:20 UTC. It had been unstable since 00:32, with IS-IS and BGP flaps. It is still down.
- **Failover path:** ce01 now sends traffic for the other site (172.21.1.0/24, behind ce03) over its interlink to ce02. The path is ce01 → ce02 → bb04 → bb06 → ce03.
- **Discards:** ce01's interlink port (eth2) is discarding about 28–49 packets per second outbound while carrying only about 1.7 Mbps, so this isn't congestion.
- **Clean elsewhere:** the other ports I checked show no errors or discards, and the MTUs on the devices I can see are consistent.
- **Optical layer:** it shows the two optical services I could find (bb02–bb03 and bb06–bb01) as up. They share one shelf, REB5-6500-B, but neither is on this failover path. The Ciena service-trail calls failed, so I couldn't trace the access circuits.

**What I inferred**
Small tests pass while bulk transfers stall, which suggests a path-MTU or size-dependent drop on a hop I can't see. The suspects are the Carrier-A access lines ACC-002 and ACC-003, and the ce01–ce02 interlink if it runs through any equipment other than a direct cable. Both access lines are Carrier-A, so the customer's belief that the lines take different routes is unproven.

**What would confirm it**
- Run a don't-fragment ping sweep (1400–1600 bytes) on each hop of the failover path to find where large packets drop.
- Ask Carrier-A for the physical routes and MTUs of all three lines.
- Open a Carrier-A ticket for ACC-001.

I also saw many unrelated BGP and link-down problems on other customers' routers (ce006.org001, ce087.org055, ce188.org114 and others), which I listed in the diagnosis as a separate item.
