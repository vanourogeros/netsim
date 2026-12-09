<!-- cost_usd=0.4146439 turns=21 duration_ms=44346 -->
The access line from ce01.custa to bb03 (circuit ACC-001) failed at about 18:55:37Z and is still down. I'm fairly sure of that part. I'm less sure why traffic on the backup path is being lost.

**What failed:** ce01's eth1 went down, and bb03 logged "Network is down" on eth3. The IS-IS adjacency between the two dropped on both ends in the same second. That points to a carrier or line fault, not a router configuration fault.

**Failover:** BGP from ce01 to bb01 and bb02 recovered at 18:56:52. ce01 is now reaching the backbone only through the ce02 interlink and ce02's line to bb04. All BGP sessions and the other core and access links are up.

**Why traffic is only partly passing:**
- Everything from ce01 now squeezes through that single detour.
- ce01's eth2 is dropping packets (up to 17 per interval).
- Queues are building on ce01 and ce02 eth2 and on bb04 eth3.
- I couldn't tell whether the cause is an MTU mismatch, a shaper or capacity limit, or plain congestion. This part is not proven.
- I also didn't confirm whether ACC-001 and ACC-002 share a physical path, which would explain the customer's "different routes" belief.

**Other things I noticed:**
- Every router restarted FRR at 18:54:21Z, about three minutes before the failure.
- LDP shows zero sessions on all routers, even though LDP is configured on the customer routers.
- ce01 has one IS-IS route in its routing table that isn't installed in its forwarding table.

**What I'd do next:**
1. Open a ticket with Carrier-A for ACC-001 and ask for the physical routes of ACC-001 and ACC-002.
2. Check the optical and physical layer on ce01 eth1 and bb03 eth3.
3. Test large-packet pings (DF set) across the interlink and ce02's line to bb04, and check shaping on those links.
4. Find out why FRR restarted everywhere and why LDP has no sessions.

I've submitted the diagnosis with a confidence of 0.6.
