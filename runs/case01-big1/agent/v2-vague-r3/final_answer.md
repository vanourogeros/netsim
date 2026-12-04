<!-- cost_usd=1.1402634 turns=54 duration_ms=101503 -->
## Ticket summary: applications not reachable

**Status: still ongoing** at 10:53:07 UTC. I submitted the diagnosis with confidence 0.75.

**Fault:** `aaa-1`, the primary gateway at site aaa (`172.16.2.0/24`), restarted and its overlay routing hasn't recovered. The ticket names no site or application, so linking it to aaa is my inference from the telemetry.

**Timeline (UTC)**

| Time | Event |
|---|---|
| ~10:51:47 | `aaa-1` goes silent and peers lose their tunnels to the site. Other gateways drop OSPF routes. |
| 10:52:07 / 10:52:17 | Routing and HA services start again on `aaa-1` and `aaa-2`. Leftover process ID files on both suggest an unclean restart. |
| 10:52:12 | `aaa-1` becomes VRRP master. |
| 10:52:15 onwards | Tunnels to `aaa-1` are up, but its OSPF neighbours never reach Full. |

**Evidence**
- All 26 OSPF neighbours on `aaa-1` are stuck in ExStart, and it has no OSPF routes in its forwarding table (219 before).
- Peers show the same stuck adjacency, while `aab-1`'s other neighbours are all Full.
- Other sites were still sending pings to the aaa host after the restart. No traffic from the aaa LAN was sampled after 10:51:46, though sampling is only 1 in 100.
- The aaa LAN is still using `aaa-1` as its gateway, even though it has no overlay routes.

**Likely cause (not verified):** a tunnel MTU mismatch on `aaa-1` after the restart. The stuck states fit that pattern, but I had no MTU data or running config to confirm it. Dropped OSPF database packets would be the other explanation.

**Next steps**
1. On `aaa-1`, compare tunnel MTU with the peers (for example `gre1` against `hq-1`) and check `show ip ospf neighbor`. Fix any mismatch and make sure it survives a reboot.
2. If you need a quicker workaround, fail over to `aaa-2`. First confirm it can form adjacencies with the correct MTU, because it restarted too.
3. Find out why both gateways restarted. The customer says nothing changed on their side, so check our change records, power and hypervisor.
4. Ask the customer which applications and locations are affected, and retest after the fix.

**Separate issues to follow up** (not shown to cause this ticket):
- Some tunnels to other sites have been fully down since about 10:51:10.
- `bak-2` has intermittent loss on most of its tunnels.
- The `hq` and aaa gateways report full connection-tracking tables.
- There are DHCP "no free leases" messages at `hq`, aaa and aab.
