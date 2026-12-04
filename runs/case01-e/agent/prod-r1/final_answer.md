<!-- cost_usd=0.6009625000000001 turns=46 duration_ms=96129 -->
**The problem is still ongoing as of 08:28:11Z.** HQ can't reach site aaa because OSPF on `aaa-1`, the active gateway, hasn't re-formed its adjacencies since the restart. I submitted the diagnosis with 0.55 confidence: the failure point is well supported, but the reason for it isn't proven.

**What's broken**
- `aaa-1` restarted at 08:27:11 and became VRRP master again at 08:27:15.
- Its neighbors `hq-1` and `aab-1` have been stuck since about 08:27:16. `aaa-1` shows both in ExStart, `hq-1` shows it in Exchange with retransmissions, and `aab-1` shows it in ExStart.
- `aaa-1` has learned no OSPF routes, and `hq-1` has no route to 172.16.2.0/24. Traffic from 172.16.1.0/24 therefore only matches the ISP default route.

**Why the gateway looks fine**
- The ISP line probes and `aaa-1`'s tunnel monitors are green, and I saw no interface errors or drops.
- OSPF hellos are getting through, and the interface MTUs are 1476 on the tunnels I checked.
- The tunnels to the backup gateways have no neighbors by design, because backups run them as passive.

**Likely cause (inference)**
`aaa-1` appears not to receive or accept the OSPF database description packets from either neighbor, while hellos still arrive. That points to `aaa-1`'s inbound side, such as a packet filter or a rejection by `ospfd` after the power cycle. A problem on its line, LINE-0031, is less likely but not ruled out. A simple MTU or packet-size fault doesn't fit well, though I couldn't test path MTU. I also couldn't view firewall rules or capture packets.

The adjacencies had been stuck for only about 55 seconds when I looked. That's much longer than the few seconds they took earlier, but please re-check first.

**Next steps**
1. Re-run `show ip ospf neighbor` on `aaa-1`, `hq-1` and `aab-1`.
2. On `aaa-1`, capture OSPF traffic on `eth2` and `gre1`, and check the nftables/iptables drop counters.
3. Enable OSPF packet and neighbor debugging with informational logging. The current errors-only logging would hide a rejection reason.
4. Test path MTU between 198.18.1.2 and 198.18.3.2 with the don't-fragment bit set.
5. Try clearing the neighbors or restarting `ospfd`. If service is urgent, do a controlled failover to `aaa-2`, which uses a different line.
6. Confirm the fix with a test from 172.16.1.10 to 172.16.2.10.

**Unrelated:** `aac-1`'s two secondary tunnels (t15 and t16) are down because their line, LINE-0072, is provisioned but not in use.
