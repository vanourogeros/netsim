<!-- cost_usd=0.44723149999999995 turns=46 duration_ms=57893 -->
## Diagnosis: tunnel MTU mismatch on aaa-1 (still ongoing)

**Cause:** After the power outage, aaa-1 came back (about 14:32:35) with **MTU 1400 on all its GRE tunnels** (gre1, gre3, gre11, gre12), while its peers use **1476**. OSPF can't finish the database exchange, so site aaa has no overlay routes.

**Evidence**
- aaa-1 logs `Neighbor 10.255.0.1 MTU 1476 is larger than [gre1] MTU 1400` repeatedly, and the same for aab-1 on gre11.
- aaa-1 is stuck in ExStart with hq-1 and aab-1, and hq-1 shows aaa-1 stuck in Exchange.
- aaa-1 has no OSPF routes to remote sites, and hq-1 has no route to 172.16.2.0/24.
- host1 → host2 probes have been at 100% loss since about 14:32:20, with partial loss from 14:32:10. host1 reaches the other two sites without loss after startup.
- At 14:31:22, before the last restart, aaa-1's adjacencies with hq-1 and aab-1 reached Full.

**Why the gateway looks fine:** the WAN line probes are up, the tunnels to hq-1 and aab-1 show up, and aaa-1 is VRRP master. aaa-2 stays in backup with passive tunnels, which appears to be normal standby behaviour, so it hasn't taken over.

## What to do
1. On aaa-1, set the four tunnels back to MTU 1476, for example `ip link set dev gre1 mtu 1476`.
2. Find where 1400 comes from, such as a boot or provisioning script or an unsaved earlier fix, and correct it so the next reboot doesn't repeat this.
3. Check that OSPF reaches Full, hq-1 learns 172.16.2.0/24, and 172.16.1.0/24 can reach 172.16.2.10.
4. If the MTU fix has to wait, consider a controlled failover to aaa-2, whose tunnels are at 1476. Confirm that OSPF becomes active on them after the switch.
5. Avoid `ip ospf mtu-ignore` as a permanent fix, because it only hides the mismatch.

## Separate issue to follow up
The WAN line on **hq-2** (LINE-0021, eth2) went down from about 14:32:10 to 14:32:25, and again from about 14:33:20 to 14:33:30. hq-2 is the HQ standby, so this isn't causing the ticket, but it weakens HQ redundancy. Raise it with the ISP.

I made no changes to any device, and I submitted the diagnosis as **ongoing** with confidence 0.95.
