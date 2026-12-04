<!-- cost_usd=0.8388935000000001 turns=51 duration_ms=87207 -->
## Site aaa unreachable from HQ: still ongoing at 10:53:07 UTC

**What's wrong:** OSPF over the SD-WAN tunnels did not recover after aaa-1 rebooted. All 26 of its neighbours are stuck in ExStart and it has no OSPF routes installed, so HQ has no route back to 172.16.2.0/24. The gateway can look healthy because the tunnels are up and neighbours are visible.

| Time (UTC) | Event |
|---|---|
| ~10:51:00 | aaa-1 has 219 OSPF routes installed; traffic to and from the site is seen |
| ~10:51:46–10:52:07 | aaa-1 is down; HQ loses 22 OSPF routes |
| 10:52:07–10:52:12 | aaa-1 routing restarts and it becomes VRRP master; aaa-2 restarts at 10:52:17 as backup |
| 10:52:15–10:53:05 | Adjacencies stay stuck: hq-1 shows aaa-1 in Exchange; aaa-1, aab-1 and baa-1 show ExStart |

**Likely cause (about 75% confidence):** an MTU mismatch, with aaa-1's tunnel interfaces coming back with a smaller MTU than its peers use. The neighbour states and the traffic pattern on `gre1` fit this, but I had no MTU data or router CLI to confirm it. The main alternative is something on aaa-1 dropping the larger OSPF database packets.

The window since the reboot is under a minute. After the earlier start, though, routes were back within about 20 seconds.

**Next steps:**
1. On aaa-1, run `show ip ospf interface gre1` and `ip -d link show`, and compare the MTU with hq-1.
2. If it differs, correct it on all aaa-1 tunnels and make it persist across reboots. Check aaa-2 as well.
3. If it matches, capture OSPF traffic on `gre1` and check the firewall drop counters.
4. Confirm the fix: adjacencies reach Full, HQ relearns 172.16.2.0/24, and 172.16.1.10 can ping 172.16.2.10.

aaa-2 is not currently a backup path. It has no OSPF neighbours, which is expected for a standby, so check its tunnel settings before failing over to it. Avoid `ip ospf mtu-ignore` as a permanent fix.

I've submitted the diagnosis. The disk usage, NTP, conntrack and DHCP warnings in the logs don't appear related to this ticket.
