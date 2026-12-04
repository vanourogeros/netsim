<!-- cost_usd=1.0941885 turns=59 duration_ms=112526 -->
## Ticket summary: site aaa is cut off, and the problem was still ongoing at 10:53

**What's wrong:** aaa-1 is the active (VRRP master) gateway for site aaa (172.16.2.0/24), but it has no OSPF routes in its forwarding table.

| Time (UTC) | Event |
|---|---|
| ~10:51:46 | aaa-1 drops out of routing, and the other gateways I checked (hq-1, bad-1, aab-1) lose 22 routes. |
| 10:52:07–12 | FRR and keepalived restart on aaa-1, which takes the master role again. The logs don't show why. |
| 10:52:15 onward | All 26 of aaa-1's OSPF neighbours are stuck in ExStart, and its OSPF routes stay at 0 (previously 219). |

**Impact:** Users at aaa can't reach internal applications elsewhere, and other sites get no sign of replies from 172.16.2.10. aaa-2 doesn't take over because VRRP doesn't react to a routing failure.

**Likely cause (inferred):** an MTU mismatch on aaa-1's tunnels, with its MTU lower than its peers'. The neighbour states fit this, since hq-1 gets as far as Exchange while aaa-1 stays in ExStart. I had no MTU data or running config to confirm it. Large packets being dropped on the path to aaa-1 (LINE-0031) is a less likely alternative.

**What to do next:**
1. On aaa-1, compare the MTU on the tunnels and eth2 with the peers', and capture the OSPF database-description packets on gre1.
2. Find out what restarted aaa-1, and aaa-2 at 10:52:17, and check for config changes.
3. Fix the MTU. If that will take a while, fail the virtual IP over to aaa-2, after checking its MTU and confirming its OSPF adjacencies come up.
4. Confirm all neighbours reach Full, the routes return and users at aaa can reach the applications.
5. Afterwards, make VRRP track OSPF health.

**Limits:** The customer didn't name any locations, so please confirm they match site aaa. I didn't check all 570 devices exhaustively. The widespread conntrack, DHCP, NTP and "over-advertised route" messages are not tied to this ticket by anything I found.

I submitted the diagnosis with confidence 0.8.
