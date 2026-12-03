<!-- cost_usd=0.6133181 turns=36 duration_ms=46615 -->
## Diagnosis: the problem is still ongoing

**Cause:** after the power outage, `aaa-1` came back with **MTU 1400 on all its GRE tunnels** (gre1, gre3, gre11, gre12). The peers I checked use 1476, so OSPF adjacencies can't complete.

**Evidence**
- On `aaa-1`, OSPF to `hq-1` (gre1) and `aab-1` (gre11) is stuck in ExStart. The log repeats `MTU 1476 is larger than [gre1]'s MTU 1400`.
- `aaa-1` has no learned OSPF routes, and `hq-1` has no route to 172.16.2.0/24.
- Probes to and from `host2` (172.16.2.10) show 100% loss in the latest interval. This affects all other sites, not just HQ.
- Both adjacencies were Full at 14:22:13, before `aaa-1` restarted at about 14:23:27.

**Why the gateway looks fine:** the ISP line and tunnel monitors on `aaa-1` recovered after the reboot, and it is VRRP master. The backup `aaa-2` has the correct MTU of 1476 but keeps OSPF passive while in backup, and it hasn't taken over.

## Actions
1. On `aaa-1`, run `ip link set dev <if> mtu 1476` for gre1, gre3, gre11 and gre12.
2. Fix the persistent or boot-time interface setup so 1400 doesn't return at the next reboot. I couldn't inspect it, so that being the source is an inference.
3. Check that OSPF reaches Full, that `hq-1` learns 172.16.2.0/24, and that 172.16.1.0/24 can ping 172.16.2.10.
4. If the fix will be delayed, consider a controlled failover to `aaa-2`, and confirm its adjacencies form once it is master.

## Separate item to watch
The tunnel from `aaa-1` to `hq-2` (gre3) dropped briefly twice, at about 14:22:57–14:23:27 and 14:24:07–14:24:17. The first drop started before the reboot, and I didn't find the cause. It was up at the last sample and doesn't explain this outage, since `hq-1` is the active HQ gateway.

I submitted the diagnosis as `mtu_mismatch` on `aaa-1`, with status ongoing and confidence 0.97. I made no changes to any device.
