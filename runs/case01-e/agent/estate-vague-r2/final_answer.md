<!-- cost_usd=0.6845047 turns=44 duration_ms=76290 -->
**The problem was still present at the last sample (08:28:07Z).** Site **aaa** (LAN 172.16.2.0/24) is cut off at the routing level. I put overall confidence at about 0.7. The ticket names no location, so linking it to aaa rests on telemetry.

**Timeline (UTC, today)**
- **08:26:12:** `aaa-1` had converged with 15 OSPF routes installed.
- **About 08:26:47–52:** the aaa site went dark. `hq-1` lost its tunnels to `aaa-1` and `aaa-2`, and other sites lost 4 routes each.
- **08:27:11 and 08:27:21:** routing and VRRP restarted on `aaa-1` and then `aaa-2`. "Zombie pid file" messages suggest an unclean stop. I found no cause in the logs.
- **08:27:17 onward:** tunnels show up again, but OSPF has not recovered. `aaa-1` has no OSPF routes and is stuck in ExStart with `hq-1` and `aab-1`. `hq-1` shows Exchange towards it, and `aab-1` shows ExStart.

**Likely cause (inferred):** the MTU on `aaa-1`'s tunnels is now smaller than on its neighbours. That fits the neighbour states, and small hellos and tunnel probes would still pass. I couldn't read the running config or MTU, and lost database description packets aren't ruled out.

**What to do**
1. On `aaa-1`, run `show ip ospf neighbor` and `show ip ospf interface`. Compare the `gre1` and `gre11` MTU with `hq-1 gre1` and `aab-1 gre11`.
2. If they differ, fix the MTU persistently and confirm the neighbours reach Full and the routes return. If they match, capture OSPF packets at both ends and compare running with intended config.
3. Don't fail over to `aaa-2` as a workaround until you've checked its MTU and config.
4. Find out why both aaa gateways restarted.
5. Confirm with the customer that the affected users are at aaa.

**Caveat on timing:** the ticket says "since a while", but I only see this outage from about 08:26:47, with about a minute of data after the restart. If users were affected well before then, check for another cause.

**Separate issues**
- The `hq-1` to `aac-1` secondary tunnel (`t15`) was down in every sample I checked. The primary tunnel is up.
- The fleet-wide "over-advertised route" messages and other log noise showed no link to this outage, though I didn't investigate them in depth.

I submitted the diagnosis and changed nothing on the network.
