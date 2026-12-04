<!-- cost_usd=0.7521567 turns=43 duration_ms=69464 -->
**Site aaa is still unreachable as of 10:53:07Z.** OSPF over aaa-1's tunnels isn't completing after the power outage. My best explanation is a GRE tunnel MTU mismatch (confidence about 0.75). I inferred it from telemetry and haven't seen an actual MTU value.

**What the data shows**
- **Boot:** aaa-1 came back at 10:52:07 and became VRRP master at 10:52:12. aaa-2 is backup, so HA looks fine.
- **OSPF:** all 26 of aaa-1's neighbours are stuck in ExStart. hq-1 sees aaa-1 in Exchange, while its other 26 neighbours are Full.
- **Routes:** aaa-1 has no OSPF routes installed (219 before the outage). hq-1 has dropped from 217 to 195.
- **Tunnel:** gre1 is up with no errors and packets pass both ways. The state pattern fits aaa-1 rejecting its peers' database description packets because their MTU is larger than its own.
- **Scope:** every aaa-1 tunnel is affected, not just the ones to HQ.

Only about 55 s had passed since the neighbours reappeared. After the earlier restart at 10:50:36, they were Full with routes installed within about 20 s, so this looks stuck rather than still converging. Please re-check to confirm.

**Next steps**
1. Compare MTU on aaa-1's GRE interfaces and eth2 with the peer side (`ip link show gre1` on aaa-1 and hq-1, `show ip ospf interface gre1`).
2. Restore the matching MTU on all aaa-1 tunnels and save it so it survives a reboot. Avoid just setting `mtu-ignore`, which hides the mismatch.
3. Confirm all 26 neighbours reach Full and routes return, then test from 172.16.1.0/24 to 172.16.2.0/24, including large don't-fragment pings.
4. If the MTUs already match, capture on both ends of gre1 and check for fragmentation or filtering on LINE-0031.
5. Check aaa-2, which also restarted, for the same setting before relying on it for failover.

**Noticed but not linked to this ticket:** full connection-tracking tables, disk and NTP warnings, and a changed flow-collector address since the restarts (192.168.250.1, previously 10.250.0.1). The details are in the submitted diagnosis.
