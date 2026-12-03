<!-- cost_usd=0.28604620000000003 turns=28 duration_ms=37611 -->
**Diagnosis: the problem is still ongoing. It is an MTU mismatch on aaa-1's tunnels.**

**What happened**
- The power outage took site aaa down at about 13:56:37Z, and hq-1 dropped the OSPF adjacency at 13:56:38.
- aaa-1 restarted at 13:56:52 and became VRRP master. Its tunnel monitors show up, which is why the gateway looks fine.
- Its tunnels `gre1`, `gre3`, `gre11` and `gre12` came back with **MTU 1400**, while the peer side uses **1476**.
- OSPF to the active peers is stuck: `ExStart` on aaa-1 for both, `Exchange` on hq-1 and `ExStart` on aab-1. aaa-1 logs `Neighbor 10.255.0.1 MTU 1476 is larger than [gre1]'s MTU 1400`, and the same for aab-1.
- As a result, aaa-1 has no routes to any remote site LAN.

**Impact**
- All probes to and from the aaa host are at 100% loss as of 13:57:51.
- Probes between the other sites show no loss in the latest window.
- Before the outage, these adjacencies reached `Full` and HQ to aaa probes had no loss.

**Fix**
1. On aaa-1, set MTU 1476 on all four tunnels, for example `ip link set dev gre1 mtu 1476`.
2. Check that OSPF reaches `Full` with hq-1 and aab-1, and that 172.16.1.0/24 can reach 172.16.2.0/24 again.
3. Find where the 1400 setting comes from in the boot or interface provisioning and correct it, or it may return at the next reboot. I didn't see that source in the data I had; the central FRR config I checked doesn't set an interface MTU.
4. If the fix will be delayed, a controlled failover to aaa-2 (tunnels at 1476) is a possible workaround. Verify its adjacencies after the switch.

**Not a separate fault:** aaa-1 has no neighbors on `gre3` or `gre12`, and aaa-2 has none at all. This fits the design where backup gateways keep OSPF passive. `gre3` and `gre12` still need the MTU fix, or they would likely fail the same way if hq-2 or aab-2 became master.

I made no changes, since my access is read-only. I submitted the diagnosis with confidence 0.96.
