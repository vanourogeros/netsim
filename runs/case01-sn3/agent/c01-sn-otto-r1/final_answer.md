<!-- cost_usd=0.5780075 turns=35 duration_ms=47250 -->
## Site aaa is still unreachable: tunnel MTU mismatch on aaa-1

**Status: ongoing.** Probes between host2 (172.16.2.10) and the other sites, including HQ, showed 100% loss in both directions in the latest interval.

**Cause**
- After the power outage, aaa-1 restarted at 14:23:26 and its tunnels (gre1, gre3, gre11, gre12) have **MTU 1400**. The peer tunnels I checked on hq-1 and aab-1, and those on aaa-2, have **1476**.
- OSPF from aaa-1 to hq-1 and aab-1 is stuck in ExStart (hq-1 shows Exchange). aaa-1 logs repeat `Neighbor MTU 1476 is larger than ... MTU 1400`.
- aaa-1 therefore learns no remote routes, and hq-1 has no route to 172.16.2.0/24.

**Why the gateway looks fine:** the ISP line probes and tunnel monitors on aaa-1 recovered after the reboot, and its interfaces are up. aaa-1 is also still VRRP master, so the site doesn't fail over to aaa-2.

**Actions**
1. Set MTU 1476 on all four aaa-1 tunnels. Don't use `mtu-ignore` as the permanent fix.
2. Check that OSPF reaches Full, hq-1 learns 172.16.2.0/24, and host1 can reach host2.
3. Fix whatever applies MTU 1400 at boot or in provisioning, or it may return at the next reboot.
4. If the site is needed back before then, consider a controlled VRRP failover to aaa-2. Its MTU is correct, but its OSPF adjacencies would need checking after the switch.

**Open points**
- The central FRR config doesn't specify a tunnel MTU. I inferred 1476 from the peers, aaa-2 and the adjacencies that worked before the outage. I didn't find where the 1400 comes from.
- aaa-2 also restarted (14:23:36) and is currently VRRP backup.
- Tunnel monitors on hq-2 to many sites dropped briefly around 14:22:57 and again around 14:24:07, then mostly recovered. I couldn't explain this. It doesn't account for the continuing outage, but it's worth a separate follow-up.

I submitted the diagnosis with 0.96 confidence. I made no changes to any device.
