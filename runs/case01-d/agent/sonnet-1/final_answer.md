<!-- cost_usd=0.44540979999999997 turns=37 duration_ms=51040 -->
**Site aaa is still unreachable, because aaa-1's tunnel MTU no longer matches its peers after the power outage.**

**Findings**
- aaa-1's daemons restarted at 13:56:52, and it became VRRP master again at 13:56:55. aaa-2 restarted at 13:57:02.
- aaa-1's tunnels gre1, gre3, gre11 and gre12 now have **MTU 1400**. The peer tunnels I checked on hq-1 and aab-1, and those on aaa-2, use **1476**.
- OSPF to hq-1 and aab-1 is stuck in ExStart/Exchange, and aaa-1 logs `Neighbor MTU 1476 is larger than ... MTU 1400`. Both adjacencies were Full before the restart.
- No routes are exchanged: hq-1 and aab-1 have no route to 172.16.2.0/24, and aaa-1 has no OSPF routes to the other sites.
- Probes from host1 to host2 showed 100% loss from 13:56:40 to the latest sample. Probes from host1 to host3 and host4 were clean.
- The gateway looks healthy because its interfaces and tunnel monitors are up.
- aaa-1 has no neighbor on gre3 or gre12 because hq-2 and aab-2 are backups with passive tunnels. That is expected, but those two tunnels need the MTU fix too.

**Actions**
1. On aaa-1, set MTU 1476 on all four tunnels, for example `ip link set dev gre1 mtu 1476`.
2. Make the setting persist across reboots. I infer the 1400 comes from boot-time or unsaved interface settings, but I couldn't see its source. The central FRR config doesn't show it.
3. Confirm OSPF reaches Full, hq-1 learns 172.16.2.0/24, and host1 can reach host2 again.
4. If the fix is delayed, consider a controlled failover to aaa-2 after checking its health.
5. Don't use `ip ospf mtu-ignore` as a workaround, since it only hides the mismatch.

**Separate issue:** aac-1's secondary tunnels, t15 and t16, have shown down for all the available telemetry, which starts at 13:55:42. They aren't related to this ticket but are worth a follow-up.

I submitted the diagnosis as **ongoing**, with confidence 0.97. I made no changes to any device.
