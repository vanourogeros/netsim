<!-- cost_usd=0.2576858 turns=26 duration_ms=30769 -->
## Ticket: aaa-1 site unreachable from HQ (still ongoing at 13:57:51 UTC)

**Root cause:** aaa-1's GRE tunnels came back from the restart with the wrong MTU. gre1, gre3, gre11 and gre12 are at **1400**, while the tunnels I checked on hq-1 and aaa-2 are at **1476**.

**Evidence**
- OSPF on aaa-1 is stuck in **ExStart** towards hq-1 (gre1) and aab-1 (gre11), and hq-1 shows Exchange towards aaa-1.
- aaa-1 logs repeat `Neighbor … MTU 1476 is larger than … MTU 1400` for both neighbours.
- hq-1 has no route to 172.16.2.0/24, and aaa-1 has no OSPF routes to remote sites.
- host1 → host2 probes had no loss from 13:55:50 to 13:56:30. Loss began in the 13:56:30 bucket and has been 100% from 13:56:40.

**Why the gateway looks fine:** the interfaces are up, the tunnel monitors report up with the status for all four aaa-1 tunnels back to 0, and aaa-1 is VRRP master again. Only the routing adjacencies are failing.

**aaa-2:** it also restarted, at about 13:57:02, and is in backup. Its tunnels are at 1476. Its passive tunnel interfaces and empty neighbour table appear consistent with the backup role. hq-2 and aab-2 tunnel MTUs weren't checked directly.

**Recommended actions** (I made no changes)
1. Set MTU 1476 on aaa-1's four tunnels, for example `ip link set dev gre1 mtu 1476`, and repeat for gre3, gre11 and gre12.
2. Fix the boot-time or persistent tunnel provisioning so 1400 doesn't return at the next reboot. I didn't identify where that value comes from.
3. Confirm that OSPF reaches Full, hq-1 learns 172.16.2.0/24 and the host1 → host2 probes recover.
4. If the fix is delayed, consider failing VRRP over to aaa-2, and check that its adjacencies form once it is master.
5. Don't use `ip ospf mtu-ignore` as the permanent fix, since it only hides the mismatch.

I submitted the diagnosis with status **ongoing** and confidence 0.95.
