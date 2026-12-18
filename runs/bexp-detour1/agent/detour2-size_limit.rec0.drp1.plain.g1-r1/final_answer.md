<!-- cost_usd=0.2562912 turns=20 duration_ms=46177 -->
I've submitted the diagnosis. I found the outage but not the cause of the partial traffic loss, so confidence is only about 0.35.

**Confirmed**
- **Outage:** The ce01.custa eth1 to bb03 eth3 access line (Carrier-A circuit ACC-001) went down at 00:32:15Z. bb03 logged "Network is down" on eth3, the IS-IS adjacency dropped, and both ends have open link-down problems in Zabbix.
- **Failover:** ce01's BGP sessions to bb01 and bb02 dropped and came back by 00:33:28Z. Traffic now runs ce01, interlink, ce02, ACC-002, core, bb06, ACC-003, ce03.
- **Counters:** The interfaces I checked on ce01, ce02 and ce03 show no errors.

**Not confirmed**
- **Partial traffic loss:** The customer says some traffic passes and much fails. That fits a path-MTU or fragmentation problem on a hop we can't see, most likely inside Carrier-A's network on ACC-002 or ACC-003. The 1600 MTU in NetBox describes only our own interfaces, not the carrier segments.
- **Shared carrier:** Both lines are Carrier-A, so the "different routes" assumption needs checking with them.
- **Tools:** The Ciena controller has no services matching these lines, and the router command library has no usable ping or traceroute. So I couldn't test the carrier hops directly.

**Recommended next steps**
1. Open a fault with Carrier-A for ACC-001. Ask whether ACC-001 and ACC-002 share any fibre, duct or aggregation node, and what MTU each carrier segment passes.
2. Run a don't-fragment ping sweep (1400, 1500 and 1572 bytes) across the failover path. Small packets passing while large ones fail would confirm an MTU problem.
3. Check MTU and counters on ce02 eth1, bb04 eth4, ce03 eth1 and bb06 eth4.

The ACC-001 line is still down as of ticket time, so the problem is ongoing.
