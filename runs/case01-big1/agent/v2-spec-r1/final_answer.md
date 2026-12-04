<!-- cost_usd=0.8586744000000001 turns=49 duration_ms=88059 -->
## Site aaa unreachable from HQ: still ongoing at 10:53:07 UTC

**Problem:** OSPF on aaa-1 has not recovered since the power outage. All 26 of its neighbours, including HQ, are stuck before Full, and its OSPF routes (219 before the outage) have not come back. The gateway still looks healthy because it is VRRP master, the WAN line is up and the tunnels show as up. aaa-2 is backup and has no OSPF neighbours.

**Most likely cause (about 75% confidence):** aaa-1's GRE tunnels came back with a smaller MTU than their peers'. I inferred this from the neighbour states; I couldn't read any MTU value or run commands on the router.

| Where | OSPF state toward the other end |
|---|---|
| aaa-1, all neighbours | ExStart |
| hq-1 (lower router ID than aaa-1) | Exchange |
| baa-1, aab-1, bax-1 (higher router IDs) | ExStart |

**Timeline (UTC):**
- **Before 10:51:45:** adjacencies were Full, including after an earlier restart around 10:50:36 that also hit HQ.
- **10:51:45 to 10:52:07:** aaa-1 telemetry stops, then its routing daemons restart.
- **From 10:52:15:** the neighbours are stuck.

**What to do:**
1. On aaa-1, run `show ip ospf interface gre1` and `ip link show` (eth2 and the GRE interfaces). Compare with hq-1 gre1 and baa-1 gre101.
2. Correct the MTU and make it persist across reboots. Then check that all 26 neighbours reach Full, the routes return and ping works from HQ to 172.16.2.10.
3. If the MTUs match, capture on both ends of gre1 to see whether OSPF database description packets are being dropped or filtered.
4. Check aaa-2's MTU before considering a failover to it as a temporary workaround.

**About the config:** the central config for aaa-1 and aaa-2 shows `ip ospf passive` on every tunnel. I don't think that's the cause, since aaa-1 had full adjacencies earlier and is exchanging hellos now. My assumption is that it's the HA default, lifted on whichever unit is master. The config has no MTU setting at all.

**Seen but not part of this diagnosis:**
- aaa-1 logs show NTP offset warnings and `/var/log` at 87%.
- There are DHCP "no free leases" messages at aaa, and connection-tracking table-full messages on aaa and HQ.
- Tunnel-down alerts around 10:52:40–10:53:00 include bak-2's tunnels to aaa-1 and hq-1. I didn't investigate these, so review them separately.

I've submitted the diagnosis.
