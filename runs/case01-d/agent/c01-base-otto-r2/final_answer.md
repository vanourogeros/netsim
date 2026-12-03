<!-- cost_usd=0.2635167 turns=25 duration_ms=35036 -->
## Diagnosis: tunnel MTU mismatch on aaa-1 (still ongoing)

**Impact:** Site aaa (172.16.2.0/24) is unreachable from HQ. Probes from host1 to host2 showed 100% loss at 13:57:50Z. The 5-minute probe summary shows the same loss figure from aaa to aab and aac as to HQ.

**Cause:** After the power cycle, aaa-1 (restarted 13:56:52Z) has MTU **1400** on `gre1`, `gre3`, `gre11` and `gre12`. The peer side is 1476, which I saw directly on hq-1 and in aaa-1's OSPF warnings about hq-1 and aab-1.

**Evidence:**
- OSPF to hq-1 and aab-1 is stuck in ExStart/Exchange, and aaa-1 logs `Neighbor … MTU 1476 is larger than … MTU 1400` every 5 seconds.
- aaa-1 has no OSPF routes to remote sites, and hq-1 has no route to 172.16.2.0/24.
- Before the outage, these adjacencies reached Full and HQ could ping aaa without loss.

**Why the gateway looks fine:** aaa-1 is VRRP master, its interfaces are up and the tunnel monitors report no loss. Only the OSPF database exchange fails.

**What to do:**
1. Set MTU 1476 on the four tunnels, for example `ip link set dev gre1 mtu 1476`.
2. Fix the boot-time or persistent tunnel provisioning so the value survives another reboot.
3. Check that OSPF reaches Full, hq-1 learns 172.16.2.0/24 and the probes recover.
4. If the fix is delayed, consider a controlled failover to aaa-2. Its tunnels are at 1476, but it also restarted (13:57:02Z), so check its health first.

Don't use `ip ospf mtu-ignore` as the permanent fix, because it only hides the mismatch.

**Not established:** I don't know why aaa-1 came up with 1400. A setting that wasn't saved or a wrong boot script is my best guess.

I made no changes to any device. I submitted the diagnosis as **ongoing** with confidence 0.95.
