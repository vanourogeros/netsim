<!-- cost_usd=0.5985186999999998 turns=29 duration_ms=55141 -->
I've submitted the diagnosis, but my confidence is only about 0.45. I found the link failure but not the cause of the partial loss.

- **What failed:** ce01.custa's carrier line to bb14 (ACC-001, ce01:eth1 ↔ bb14:eth3) went down at 19:14:59Z and is still down. bb14 logged "Network is down" on eth3, and ce01's error counters are clean. That points to a carrier or line fault rather than a configuration change.
- **Failover:** traffic moved onto the ce01↔ce02 interlink and out through ce02's line to bb21. IS-IS, LDP and BGP are up and up to about 27 Mbps is passing, so the failover works at the routing level.
- **Why some traffic is lost:** I couldn't isolate this. These are suspects, not confirmed causes:
  - ce01 eth2 has repeated tx drops.
  - Both CEs have one IS-IS route in the RIB that is missing from the FIB.
  - ce01's zebra is logging nexthop uninstall errors.
  - The interlink is configured with "no isis hello padding", so an MTU problem on it is possible.
- **"Different routes":** I couldn't confirm it. Both lines are Carrier-A, on the same linear core chain, so they may share a fault domain.
- **Other things I noticed:** all four devices I checked (ce01, ce02, bb14, bb21) restarted FRR at about 19:13. No alerts were raised in the last 24 h despite the outage.

Recommended next steps, in order:
1. Raise a fault with Carrier-A for ACC-001 and ask for the physical route and any conduit shared with ACC-002.
2. Find the missing FIB route on ce01 and ce02 and clear the stale nexthop state on ce01.
3. Test the interlink with large don't-fragment pings to check the MTU.
4. Ask the customer for example source/destination pairs that fail so they can be traced.
