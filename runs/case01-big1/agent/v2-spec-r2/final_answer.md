<!-- cost_usd=0.7822571 turns=45 duration_ms=83290 -->
## aaa-1 is not rebuilding its OSPF adjacencies after the power outage

**Status:** The problem was still present at 10:53:07 UTC. I had only about a minute of data after aaa-1's second restart (about 10:52:07).

**What's wrong:** aaa-1 is VRRP master for the site, but its overlay routing is stuck, so HQ (172.16.1.0/24) has no usable route to 172.16.2.0/24.

- **Adjacencies:** All 26 neighbours listed on aaa-1 were in ExStart in the latest sample. After the earlier start at about 10:50:36, they were Full within about 15 seconds.
- **Far ends:** hq-1 is stuck in Exchange towards aaa-1, and aab-1 and baa-1 are in ExStart.
- **Routes:** aaa-1's installed OSPF routes dropped from 219 to 0. hq-1's dropped from 217 to 195 and have not recovered.
- **Underlay:** The WAN and LAN interfaces are up, the line probes on LINE-0031 answer, and hq-1's packets are arriving over gre1.

**Likely cause (confidence about 0.7):** The tunnel MTU on aaa-1 is probably now lower than on its peers, possibly because a setting didn't survive the reboot. aaa-1 would then reject the peers' database description packets, which fits the neighbour states. I couldn't read any MTU value or running config, so treat this as an inference.

**Next steps:**
1. Compare `ip -d link show gre1` and `show ip ospf interface gre1` on aaa-1 and hq-1, and check `show ip ospf neighbor`.
2. If the MTUs differ, correct them on all aaa-1 tunnels and make the setting persistent. Then check that neighbours reach Full and that 172.16.1.10 can ping 172.16.2.10.
3. If they match, compare running and intended FRR config and capture the OSPF packets on gre1.
4. If the fix will take a while, use `ip ospf mtu-ignore` as a temporary workaround, or fail over to aaa-2. Check aaa-2's tunnels first, since it also restarted and has no OSPF neighbours as backup.

VRRP doesn't react to the OSPF failure, so the site won't fail over on its own.

**Seen but not tied to this ticket:**
- aaa-2 is logging DHCP "no free leases" on the site LAN.
- Both aaa gateways have disk usage and NTP offset warnings.
- Many tunnel-down alerts opened on other devices around the same time, including one from bak-2 to aaa-1. I didn't investigate them.
- After the restarts, flow export on aaa-1, aaa-2 and hq-1 points to 192.168.250.1, while earlier log lines show 10.250.0.1. This is worth checking.

I've submitted the diagnosis.
