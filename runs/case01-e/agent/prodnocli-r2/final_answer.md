<!-- cost_usd=0.3130719 turns=23 duration_ms=46727 -->
I've submitted the diagnosis and I'm now writing up the summary for you.

**Status: still ongoing at 08:28:11Z.** Only about a minute of data exists since aaa-1 restarted, but its OSPF adjacencies were still stuck. Before the outage they came up in about 12 s.

**What's wrong**
- aaa-1 restarted at 08:27:11 and became VRRP master at 08:27:15.
- OSPF to hq-1 (`gre1`) is stuck: aaa-1 shows ExStart and hq-1 shows Exchange.
- OSPF to aab-1 (`gre11`) is stuck in ExStart on both ends.
- aaa-1 has no OSPF routes installed (down from 15), and hq-1 and aab-1 each lost 4. That is why HQ can't reach 172.16.2.0/24.
- The tunnels report up, interfaces show no errors or drops, and the routing daemons are running, so the gateway looks fine at first glance.

**Likely cause (about 72% confidence):** the GRE tunnel MTU on aaa-1 is now lower than on its peers, possibly because a setting wasn't saved and was lost at reboot. The pattern of stuck states fits this, but I couldn't read any MTU values or run commands on the routers.

**Next steps**
1. Compare MTUs on aaa-1, hq-1 and aab-1 using `ip link show` and `show ip ospf interface` on `gre1` and `gre11`.
2. If they differ, correct aaa-1's tunnels (`gre1`, `gre3`, `gre11`, `gre12`) and make the setting persistent. Don't rely on `ip ospf mtu-ignore` as a permanent fix.
3. Check aaa-2's tunnels too. It restarted at 08:27:21, and a failover could hit the same problem.
4. If the MTUs match, capture OSPF packets on `gre1` at both ends, test large don't-fragment pings across the tunnel, and compare aaa-1's running config with the intended one.
5. Confirm both adjacencies reach Full and that 172.16.1.0/24 can reach 172.16.2.10.

**Not the cause of this ticket:** aac-1's secondary tunnels (`t15`/`t16`) are down, which fits its second ISP line being inactive. The backup gateways have no OSPF routes installed, apparently by HA design.
