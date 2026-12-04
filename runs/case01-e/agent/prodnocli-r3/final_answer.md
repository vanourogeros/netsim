<!-- cost_usd=0.3610156 turns=31 duration_ms=53939 -->
**The fault is still present as of 08:28:11Z.** The most likely cause is a tunnel MTU mismatch on aaa-1 after the reboot, but I inferred that and couldn't observe it directly (confidence about 0.7).

**What happened**
- **Outage:** the tunnels to both aaa gateways dropped around 08:26:52.
- **Recovery:** aaa-1 restarted at 08:27:11, its tunnels were up a second later, and it took over as VRRP master at 08:27:15. aaa-2 restarted at 08:27:21 and is backup.
- **Fault:** since 08:27:17, OSPF on aaa-1 has been stuck in database exchange.
  - To hq-1 (gre1), aaa-1 shows ExStart and hq-1 shows Exchange.
  - To aab-1 (gre11), both ends show ExStart.
- **Impact:** aaa-1 has no OSPF routes in its forwarding table, so HQ (172.16.1.0/24) can't reach 172.16.2.0/24.

**Why the gateway looks fine:** the ISP line is up, the tunnels show 0% loss, and the routing and HA daemons are running. Small probes and OSPF hellos would still get through with an MTU problem.

**What I couldn't confirm:** I had no router CLI access, MTU metrics or MTU log messages. It had also been stuck for only about 55 s when I looked, although adjacencies reached Full within about 10 s at the earlier startup. A packet-size or path problem affecting OSPF on aaa-1's tunnels is the less likely alternative.

**Next steps**
1. On aaa-1, run `show ip ospf neighbor` and `show ip ospf interface`, and compare `ip link show` MTU on the tunnels and eth2 with the peer ends.
2. If the MTUs differ, correct aaa-1 and make the setting survive a reboot. Don't rely on `ip ospf mtu-ignore` as the fix.
3. If they match, capture OSPF packets on both ends of gre1 and test large do-not-fragment pings.
4. Failing over to aaa-2 is a possible workaround, but check its tunnel MTUs first.
5. After the fix, confirm the neighbours reach Full, hq-1 learns 172.16.2.0/24 again, and 172.16.1.10 can reach 172.16.2.10, including TCP transfers.

**Unrelated:** aac-1's secondary tunnels (t15 and t16) have been down for the whole window, probably because its second line, LINE-0072, isn't in use.

I've submitted the diagnosis.
