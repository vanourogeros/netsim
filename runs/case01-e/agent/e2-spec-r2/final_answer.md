<!-- cost_usd=0.6469096 turns=48 duration_ms=74022 -->
**The problem is still ongoing as of 08:28:11 UTC.** After the power cycle, OSPF on aaa-1 hasn't re-formed, so HQ hasn't regained its routes to the site. The likely cause is a tunnel MTU mismatch, but I haven't confirmed that directly (confidence about 0.7).

**What the telemetry shows**
- **Before the outage:** aaa-1's adjacencies to hq-1 and aab-1 were Full, and sampled traffic flowed between 172.16.1.0/24 and 172.16.2.0/24.
- **After the 08:27:11 restart:** aaa-1 became VRRP master and its tunnels came back up.
- **OSPF since about 08:27:17:**

| View | Neighbour state |
|---|---|
| aaa-1 towards hq-1 | ExStart |
| hq-1 towards aaa-1 | Exchange/Loading |
| aaa-1 towards aab-1, and aab-1 towards aaa-1 | ExStart |

- **Routes:** aaa-1 has no OSPF routes in its forwarding table, and hq-1 is still down from 13 to 9.
- **Not the cause:** IKE, the eth2 line probes, the routing and HA daemons, and the VRRP roles all look healthy.

**Why I suspect MTU:** this pattern fits aaa-1 having a smaller tunnel MTU than its peers and rejecting their database description packets. There's no MTU metric or log message to prove it. We also only have about 50 seconds of post-reboot data, though before the outage the adjacencies reached Full within about 10 seconds.

**What to do next**
1. Compare the MTU on aaa-1 `gre1` and `gre11` with hq-1 `gre1` and aab-1 `gre11`, using `ip link show` and `show ip ospf interface`.
2. If they differ, correct it on all aaa-1 tunnels and make it persist across reboots. Check aaa-2's tunnels too, so a failover doesn't hit the same fault.
3. If they match, run don't-fragment pings of increasing size over t1 and t11, and capture OSPF packets on `gre1`.
4. Confirm the adjacencies reach Full, hq-1 has a route to 172.16.2.0/24, and 172.16.1.10 can reach 172.16.2.10, including a large transfer.

**Separate issue:** hq-1 tunnel t15 to aac-1 (regional-secondary) was down for the whole 10-minute window I checked, so it needs its own follow-up.

I've submitted the diagnosis. I made no changes to any device.
