<!-- cost_usd=0.3373399 turns=30 duration_ms=65824 -->
I've submitted the diagnosis. My confidence is about 0.5, because the cause of the slow transfers is inferred and not tested.

**What is confirmed**
- **Outage:** Carrier-A access line ACC-001 (ce01 eth1 to bb03 eth3) went down at about 00:30:54 UTC on 2026-12-16. Both ends are still down, and IS-IS dropped its adjacency again at 00:35:20.
- **Failover path:** ce01 now reaches the backbone through the ce02 interlink, then ce02's access line to bb04. From bb04 the traffic goes bb04 → bb05 → bb06 → ce03. The counters show the load on that route.
- **Visible hops:** Every hop I can see on that path is up with zero errors or discards.

**What is inferred**
- **Likely cause:** Small tests pass and bulk transfers stall. That fits a size-dependent drop, such as an MTU or path-MTU black hole, on a hop I can't see into.
- **Suspect hop:** The main suspect is the bb04–bb05 core link. It runs as Ciena optical service CORE-004, which shows up but isn't proven clean. The 9100 MTU is only what NetBox and the router configs say for the router ports. It doesn't show what the optical gear in between passes.
- **Shared route:** The customer believes the two lines take different routes. Both are Carrier-A circuits, and I found no evidence either way on a shared path.

**What I couldn't establish**
- The cause of the ACC-001 outage.
- Which hop drops the large frames. I couldn't run pings with these tools, so I couldn't test that.

**Recommended next steps**
1. Open a ticket with Carrier-A on ACC-001. Ask whether ACC-001 and ACC-002 share a duct or node.
2. Run DF-bit pings of increasing size from ce02 toward bb04, bb05, bb06 and ce03 to find where large frames drop.
3. Check the Ciena ports and frame-size settings for CORE-004 and the bb04–bb06 service.
4. As a workaround, lower the TCP MSS or client-port MTU on ce01, ce02 and ce03 until the link is fixed.
