<!-- cost_usd=0.7876370999999999 turns=51 duration_ms=91880 -->
I've submitted the diagnosis and am now writing up the summary for you.

**The problem was still ongoing at the last sample (about 08:28:07 UTC): OSPF on `aaa-1`, the active gateway at site aaa, isn't completing its adjacencies.** The ticket names no customer or site, so tying it to aaa is my inference. My overall confidence is 0.7.

**Impact:** `aaa-1` has no OSPF routes in its forwarding table. Users at aaa (172.16.2.0/24) should be unable to reach other sites, and other sites unable to reach aaa.

**Evidence**
- **Before:** from 08:26:12 to 08:26:47, `aaa-1` was healthy with 15 OSPF routes.
- **Interruption:** from about 08:26:47, peers lost routes. `aaa-1` restarted its routing and HA services at 08:27:11, and `aaa-2` did the same at 08:27:21. I don't know what triggered either restart.
- **Since 08:27:17:** the adjacencies with `hq-1` and `aab-1` have been stuck in ExStart or Exchange.
- **Misleading green checks:** `aaa-1`'s tunnel monitors and ISP line probes look healthy, and it remains VRRP master, so there has been no failover.

**Likely cause (not confirmed):** an MTU mismatch on `aaa-1`'s tunnels, or a path MTU problem on its ISP line, LINE-0031. The adjacency states fit this, but I couldn't read the running MTU and found no log message confirming it.

**Next steps**
1. Compare the MTU on `aaa-1`'s `gre` interfaces and `eth2` with its peers, and check the running config against the intended one.
2. Send do-not-fragment pings of increasing size to `hq-1` and `aab-1`, over both the tunnel and the underlay.
3. Correct the MTU, or take it up with the ISP if the path is at fault. Check `aaa-2` before failing over to it.
4. Confirm the adjacencies reach Full and the routes return, then ask the customer to test and to confirm which sites are affected.
5. Find out what restarted both aaa gateways, since the customer says nothing was changed.

**Separate issue:** the second ISP line on `aac-1` (LINE-0072) has been down for at least two hours. The site still reaches HQ over its other line, but it needs its own ticket.

I also saw widespread log noise across other sites and a few gateway pairs with no OSPF neighbours (for example eav, gat and hem). I didn't investigate those.
