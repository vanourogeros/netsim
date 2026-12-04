<!-- cost_usd=0.6157532000000001 turns=49 duration_ms=100038 -->
**Site aaa is still unreachable from HQ (as of 08:28:11Z).** aaa-1's OSPF adjacencies haven't reached Full since it restarted, so HQ has no route to 172.16.2.0/24.

**Evidence**
- aaa-1 restarted at 08:27:11 and became VRRP master at 08:27:15. aaa-2 restarted at 08:27:21 and is backup.
- aaa-1 shows both hq-1 and aab-1 stuck in **ExStart**. hq-1 shows aaa-1 in **Exchange** and keeps retransmitting, and aab-1 shows it in ExStart. There has been no progress since about 08:27:17.
- hq-1 has no route to 172.16.2.0/24, and aaa-1 has learned no remote routes.
- Hellos pass, tunnel monitors show 0% loss, ISP probes are up and the daemons are running. That's why the gateway looks fine.
- The missing adjacencies to hq-2 and aab-2 are expected, because backup gateways keep their tunnels passive.

**Likely fault location:** database description (DBD) packets from the peers are either not reaching OSPF on aaa-1 or are being rejected by it. It happens with two different peers, which points to aaa-1 or its inbound path (LINE-0031).

**What I couldn't establish:** the exact mechanism. The tunnel MTUs match at 1476, so the usual MTU mismatch isn't shown. A local packet filter on aaa-1 is one candidate, but I couldn't see it with the read-only tools. I also had only about a minute of data after the restart. I put confidence at about 0.55.

**Next steps**
1. On aaa-1, capture `ip proto 89` on gre1 and gre11 to see whether the DBD packets arrive.
2. Check `nft list ruleset` or `iptables -L -v -n` for rules dropping OSPF or GRE.
3. Enable OSPF DD and neighbor state debugging to catch a rejection reason, and check the kernel MTUs.
4. If service is urgent, consider a controlled failover to aaa-2 after checking its health. Its adjacencies haven't been proven since its restart.
5. After the fix, confirm both neighbors are Full, hq-1 has the 172.16.2.0/24 route, and 172.16.1.0/24 can reach 172.16.2.10.

I've submitted the diagnosis. I made no changes to any device.
