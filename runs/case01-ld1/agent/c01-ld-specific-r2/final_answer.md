<!-- cost_usd=0.6740294000000001 turns=39 duration_ms=55019 -->
## Site aaa still unreachable: tunnel MTU mismatch on aaa-1

**Status: ongoing** as of 00:02:36Z. I've submitted the diagnosis with 0.96 confidence.

**Cause:** aaa-1 came back from the power outage with MTU **1400** on `gre1`, `gre3`, `gre11` and `gre12`, while the peers use **1476**. OSPF can't finish its database exchange, so no routes are shared between aaa-1 and the other sites.

**Evidence**
- **OSPF state:** aaa-1 is stuck in ExStart with hq-1 and aab-1, and hq-1 shows Exchange. aaa-1 keeps logging `Neighbor MTU 1476 is larger than ... MTU 1400`.
- **Routes:** hq-1 has no route to 172.16.2.0/24, and aaa-1 has no OSPF routes to remote LANs.
- **Timeline:** Probes from HQ to aaa started failing around 00:01:13Z. aaa-1 restarted at 00:01:36Z and became VRRP master again.
- **Before the outage:** aaa-1's adjacencies reached Full at 23:35Z with no MTU warnings.
- **Why the gateway looks fine:** interfaces, the ISP line, VRRP and the tunnel monitors have all recovered.

**What to do**
1. Set MTU 1476 on the four tunnels on aaa-1, for example `ip link set dev gre1 mtu 1476`.
2. Make the setting persist across reboots, and find where 1400 came from. The central FRR config doesn't specify an MTU.
3. Check that OSPF reaches Full, hq-1 learns 172.16.2.0/24, and pings from host1 to host2 succeed.
4. If the fix is delayed, consider a controlled failover to aaa-2, whose tunnels are at 1476. Confirm that OSPF comes up on it once it is master. It currently has no neighbours, which fits its standby role.

**Separate issues to follow up (not the cause of this ticket)**
- Many of hq-2's tunnels, including those to aaa-1 and aaa-2, repeatedly drop together, starting before the outage. hq-2 is the standby, but this weakens HQ redundancy, so check its ISP line.
- bai-1 logs a similar OSPF MTU mismatch on `gre93`.

I made no changes on any device.
