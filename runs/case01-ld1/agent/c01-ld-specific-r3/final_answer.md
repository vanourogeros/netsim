<!-- cost_usd=0.8835131 turns=48 duration_ms=59540 -->
## Diagnosis: site aaa is still unreachable (ongoing)

**Root cause:** after the power outage, aaa-1's GRE tunnels (gre1, gre3, gre11, gre12) came back with **MTU 1400**, while the peers use **1476**. OSPF database exchange can't complete, so no routes are exchanged between site aaa and the rest of the network.

**Evidence**
- **Timeline:** aaa-1 went quiet around 00:01:11Z, and hq-1 dropped the adjacency at 00:01:22Z. aaa-1 restarted at 00:01:36Z and aaa-2 at 00:01:46Z.
- **OSPF:** gre1 (to hq-1) and gre11 (to aab-1) are stuck in ExStart/Exchange. aaa-1 logs `MTU 1476 is larger than [gre1]'s MTU 1400`.
- **Routing:** aaa-1 has no OSPF routes to remote sites.
- **Probes:** in the latest data, all other sites lose 100% to host2 (172.16.2.10), and host2 to host1 also fails.
- **Before the outage:** the same adjacencies reached Full after the 23:35Z start.

**Why the gateway looks fine:** aaa-1 is VRRP master, its ISP line probes succeed and the tunnel monitor shows up. None of these shows that OSPF has failed.

**Not a fault:** OSPF is passive on the tunnels of aaa-2, hq-2 and aab-2. This matches how the standby gateways are set up elsewhere, even though the central config also shows `passive` on the primaries.

## What to do
1. On aaa-1, set the MTU to 1476 on all four tunnels, for example `ip link set dev gre1 mtu 1476`. Don't work around it with `mtu-ignore`.
2. Make the setting persistent and find where the 1400 comes from, or it may return at the next reboot.
3. Check that gre1 and gre11 reach Full, hq-1 learns 172.16.2.0/24, and host1 can reach host2 again.
4. Then check that failover to aaa-2 works.

## Separate issues for follow-up
- **Tunnel t3 (aaa-1 to hq-2):** it has had short bursts of 100% loss about once a minute since at least 23:36Z. I didn't find the cause. It isn't causing this ticket, but it would matter if hq-2 became active.
- **bai-1 gre93 (towards baj-1):** it has the same kind of 1400/1476 MTU mismatch and is still logging it.

I submitted the diagnosis with 0.95 confidence. I made no changes to the network; all access was read-only.
