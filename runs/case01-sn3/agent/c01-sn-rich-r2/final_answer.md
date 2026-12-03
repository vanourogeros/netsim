<!-- cost_usd=0.6145616999999999 turns=38 duration_ms=47510 -->
## Diagnosis: aaa-1 tunnel MTU mismatch after the power outage (still ongoing)

**Cause:** aaa-1, the VRRP master for site aaa, came back from the reboot (about 14:23:26Z) with **MTU 1400 on gre1, gre3, gre11 and gre12**. The peers use 1476.

**Evidence:**
- OSPF to hq-1 and aab-1 is stuck before Full. aaa-1 repeatedly logs `Neighbor MTU 1476 is larger than ... MTU 1400`.
- The adjacencies to hq-1 and aab-1 were Full at 14:22:13Z, before the restart.
- hq-1 has no route to 172.16.2.0/24, and aaa-1 has no routes to remote LANs.
- Probes to and from host2 show 100% loss in the latest interval.
- The gateway looks healthy because its ISP line and tunnel monitors recovered at about 14:23:31Z, and it is VRRP master.

**Fix (I could not change anything):**
1. On aaa-1, run `ip link set dev <if> mtu 1476` for gre1, gre3, gre11 and gre12.
2. Correct the boot or provisioning source of the 1400 value, or it may return at the next reboot. The FRR config doesn't set an MTU.
3. Check that OSPF reaches Full, that hq-1 has 172.16.2.0/24, and that ping from 172.16.1.0/24 to 172.16.2.10 works, including large packets.
4. Don't use `ip ospf mtu-ignore` as a workaround, since it only hides the mismatch.

**Not the cause:**
- aaa-2 is the backup and has the correct MTU. Its tunnels are OSPF-passive, as are those on hq-2, the other standby I checked. I take this to be normal standby behaviour, and it explains why aaa-1 sees no neighbor on gre3 (to hq-2). I infer the same for gre12 (to aab-2). A controlled failover test would confirm aaa-2 works when it takes over.

**Follow up separately:**
- HQ-2's ISP line (LINE-0021) dropped briefly twice, at about 14:22:57Z and 14:24:07Z, flapping its tunnels, including those to site aaa.
- Some other hq-2 tunnels are steadily down. I didn't investigate them.

I submitted the diagnosis with status **ongoing** and confidence 0.95.
