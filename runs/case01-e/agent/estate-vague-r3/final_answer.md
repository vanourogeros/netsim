<!-- cost_usd=0.762556 turns=60 duration_ms=97979 -->
I've just submitted the diagnosis, and I'm now writing up the short summary for you.

**Status: still ongoing** at 08:28:11Z (latest samples 08:28:07). Site **aaa** (172.16.2.0/24) is cut off from the other sites over the overlay.

**What happened**
- Both aaa gateways appear to have restarted. Telemetry stops at 08:26:47 and returns at 08:27:12 for aaa-1 and about 08:27:22 for aaa-2, with FRR and keepalived starting afresh. I saw nothing in the logs that explains why.
- aaa-1 came back as VRRP master, but OSPF to hq-1 and aab-1 hasn't returned to Full. aaa-1 is stuck in ExStart with both; hq-1 shows Exchange and aab-1 shows ExStart.
- OSPF forwarding routes dropped from 15 to 0 on aaa-1, from 13 to 9 on hq-1 and from 15 to 11 on aab-1.
- Tunnels, IKE and ISP line probes all show up, so tunnel monitoring alone won't reveal this.

**Likely cause (inferred, about 75% confidence for the overall diagnosis):** aaa-1's tunnel MTU is smaller than its peers' since the restart. The neighbor states fit that pattern, but I had no MTU data or router commands to confirm it.

**Next steps**
1. Compare the MTU on aaa-1's GRE interfaces with hq-1 `gre1` and aab-1 `gre11`, and check `show ip ospf interface`.
2. If they differ, fix it and make it persist across reboots. Then confirm the neighbors reach Full, the routes return and host2 (172.16.2.10) is reachable.
3. Check aaa-2's MTU before considering a failover to it as a workaround.
4. If the MTUs match, test the path with large don't-fragment packets and debug the OSPF database exchange.
5. Find out why both gateways restarted, and ask the customer about power or maintenance at that site.

**To confirm with the customer:** the ticket names no location, so check that the affected applications are hosted at aaa or used from there. I didn't check every site in the fleet.

**Separate issue:** the secondary tunnels `t15` and `t16` to aac-1 have been down for at least an hour. The primaries are up, but aac has reduced redundancy.
