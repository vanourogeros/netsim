<!-- cost_usd=0.5450447 turns=30 duration_ms=41995 -->
## Diagnosis: site aaa is still unreachable (tunnel MTU mismatch on aaa-1)

**Cause:** after restarting at about 14:23:26 UTC, aaa-1 came up with **MTU 1400 on all four GRE tunnels** (gre1, gre3, gre11, gre12). hq-1's tunnels and aaa-2's tunnels use 1476.

**Effect:**
- OSPF to hq-1 (gre1) and aab-1 (gre11) is stuck in ExStart on aaa-1, and hq-1 shows Exchange. aaa-1 keeps logging `Neighbor ... MTU 1476 is larger than [...] MTU 1400`.
- aaa-1 learns no remote routes, and hq-1 has no route to 172.16.2.0/24.
- Probes between host1 (HQ) and host2 (aaa) have shown 100% loss since about 14:23:10. In the latest minute, the other sites in the returned probe results also couldn't reach host2.

**Why the gateway looks fine:** the interfaces are up, the tunnel monitors currently show up, and aaa-1 is VRRP master. aaa-2 therefore stays backup and doesn't take over.

**Timeline:** after the earlier start at about 14:22, aaa-1's adjacencies to hq-1 and aab-1 did reach Full. The problem appeared with the second restart. The intended FRR config sets no MTU, so the 1400 probably comes from OS or interface provisioning. I couldn't confirm the source.

## What to do
1. **Restore the MTU on aaa-1:** run `ip link set dev gre1 mtu 1476`, and the same for gre3, gre11 and gre12.
2. **Make it stick:** find where 1400 is being set (boot or provisioning scripts, or an unsaved change lost or introduced around the outage).
3. **Verify:** OSPF should reach Full, hq-1 should have a route to 172.16.2.0/24, and the host1↔host2 probes should recover.
4. **If the fix is delayed:** fail over to aaa-2 through VRRP. `ip ospf mtu-ignore` is only a stopgap and can leave problems with large packets.
5. **Follow-up:** have HA give up mastership when the master has no OSPF neighbours, and alert on tunnel MTU drift.

gre3 (to hq-2) and gre12 (to aab-2) currently have no OSPF neighbor, which appears to be because those peers are HA backups. With MTU 1400 they would likely hit the same fault if those peers became active. The gre3 tunnel monitor also dropped briefly at about 14:24:06–14:24:16, so check it again after the fix.

I submitted the diagnosis as **ongoing**, with confidence 0.96. I made no changes to any device.
