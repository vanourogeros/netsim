<!-- cost_usd=0.8928477 turns=69 duration_ms=124080 -->
## Ticket result: site `aaa` is still cut off from the overlay

**Status:** the problem was still ongoing at 10:53:07 UTC. The ticket doesn't name the applications, so I linked it to `aaa` from the timing and routing evidence.

**What happened (UTC)**
- **About 10:51:46:** `aaa-1` and `aaa-2` both went down, and both rebooted (uptime reset at about 10:52:06 and 10:52:16).
- **About 10:51:50:** other sites lost 22 OSPF routes (267 → 245 on the devices checked).
- **Since 10:52:15:** `aaa-1` is VRRP master again, but all 26 of its OSPF adjacencies are stuck in ExStart and it has no OSPF routes in its forwarding table.

**Impact:** remote users can't reach `172.16.2.0/24`, including `172.16.2.10`, and users at `aaa` can't reach other sites over the overlay. `aaa-2` is a passive backup, so there is no alternative path.

**Likely cause (not confirmed):** the tunnel MTU on `aaa-1` is probably lower than on its peers since the reboot. The pattern of neighbour states fits this, but I had no MTU data, running config or CLI access. The reason both gateways rebooted is unknown.

**Caveat:** I only have about 60 seconds of data since `aaa-1` booted. Adjacencies reached Full within about 5–15 seconds at the earlier 10:50 start-up, so I don't expect this to clear by itself.

**What to do now**
1. On `aaa-1`, run `show ip ospf neighbor` and `show ip ospf interface`. Compare the GRE tunnel MTU with `hq-1`, `aab-1` and `bam-1`.
2. If it differs, correct it and make it persist across reboots. If it matches, capture the OSPF database-description packets on `gre1` and test the path with don't-fragment pings.
3. Check `aaa-2`'s MTU before any failover.
4. Investigate the double reboot (power, boot reason, change records).
5. Confirm recovery with the customer, including which applications and locations they meant.

**Separate issues to follow up:** the `hq-1`–`aac-1` secondary tunnel (`t15`) has no OSPF adjacency, and `hq-2` lost 6 OSPF routes at about 10:51:11, which I didn't explain. There are also widespread warnings (full connection-tracking tables, exhausted DHCP pools, NTP and disk alerts) that I don't link to this ticket.

I submitted the diagnosis with confidence 0.75.
