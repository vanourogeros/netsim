<!-- cost_usd=1.0340152999999999 turns=64 duration_ms=104210 -->
**Site aaa (172.16.2.0/24) is cut off from the overlay, and it was still cut off at 10:53:07 UTC, when my data ends.** Its active gateway, aaa-1, rebooted and its routing hasn't recovered.

**What happened (UTC, 4 Dec)**
- **~10:51:46:** aaa-1 stopped reporting. Its uptime reset at about 10:52:06, and it became VRRP master again at 10:52:12.
- **~10:52:16:** the standby, aaa-2, also rebooted. I don't know why either one did.

**Evidence**
- All 26 of aaa-1's OSPF neighbours are stuck in ExStart, and none of its peers shows it as Full.
- aaa-1 has no OSPF routes in its forwarding table, against about 219 when healthy. hq-1 and aab-1 each lost 22 routes and haven't regained them.
- The ISP line probes are up, and the main tunnels I checked show as up, so this doesn't look like a line outage.

**Likely cause (not verified):** a tunnel MTU mismatch on aaa-1 after the reboot, which would stall the OSPF database exchange. I had no MTU data or router command access, and a filter or packet loss on aaa-1 could look the same.

**Caveats**
- Only about a minute of post-reboot data exists. Adjacencies recovered within about 10 s after an earlier restart at 10:50, so this doesn't look like normal convergence.
- The ticket names no applications or sites. Linking it to site aaa is my inference from the timing and scope.

**Next steps**
1. Compare the GRE tunnel MTU on aaa-1 with hq-1 (gre1) and aab-1 (gre11), and check `show ip ospf neighbor`.
2. If they differ, restore the correct MTU and make it persistent. If they match, capture the OSPF packets on gre1 and check aaa-1's firewall and running config.
3. Check aaa-2's config before any failover, since it rebooted too.
4. Find out why both gateways rebooted, and confirm recovery with the customer.

I submitted the diagnosis with confidence 0.75. The other alerts, including the standby tunnel-down batch and ISP outages at other sites, are noted there. I didn't establish the cause of the tunnel-down batch, so check it separately if it persists.
