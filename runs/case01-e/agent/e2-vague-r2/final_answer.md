<!-- cost_usd=0.7674333 turns=49 duration_ms=90485 -->
## Ticket summary: applications not reachable

**Still ongoing** at the last samples (08:28:07 UTC). The fault I could tie to live loss of reachability is at **site aaa (172.16.2.0/24)**. I didn't check every site exhaustively.

### What's wrong
`aaa-1`, the active gateway for the site, hasn't rebuilt its OSPF adjacencies since it restarted. Site aaa therefore can't reach HQ or other sites over the overlay, and they can't reach it.

| Time (UTC) | Event |
|---|---|
| 08:26:12–08:26:47 | Healthy: `aaa-1` fully adjacent with `hq-1` and `aab-1`, 15 OSPF routes installed |
| ~08:26:50 | Outage starts: HQ tunnels to both aaa gateways drop; `hq-1`, `aab-1` and `aac-1` each lose 4 routes |
| 08:27:11–08:27:22 | Routing and HA services restart on `aaa-1`, then `aaa-2`; the logs I read don't show why |
| 08:27:17–08:28:07 | `aaa-1` adjacencies stuck in ExStart (`hq-1` shows Exchange); `aaa-1` has 0 OSPF routes installed |

Tunnels, IPsec and the ISP line on `aaa-1` all look healthy now, so **a green tunnel dashboard is misleading here**.

### Probable cause (about 70% confidence overall)
The most likely cause is a **smaller tunnel MTU on `aaa-1`** than on its peers since the restart, which fits the stuck adjacency states. This is inferred: I had no MTU data or router command access. The main alternative is large packets being dropped on the path towards `aaa-1`.

### Next steps
1. Compare the MTU on `aaa-1`'s `gre1`, `gre3`, `gre11` and `gre12` with the far ends, and compare its running config with the intended one.
2. If the MTUs differ, correct `aaa-1` and make the change persistent. If they match, run don't-fragment pings of increasing size and capture OSPF packets on `gre1`.
3. As a workaround, consider failing over to `aaa-2`, but check its settings first because it restarted too.
4. Find out why both aaa gateways restarted, since the customer says nothing changed.
5. Verify that adjacencies reach Full, routes return and 172.16.2.10 can reach 172.16.1.10, then confirm with the customer.

### Separate issues to follow up
- Tunnel `t15` (`hq-1` to `aac-1`, secondary) was already down before this outage.
- Some other primary gateways, such as `gat-1` (unchanged for 6 hours) and `hem-1`, show no installed OSPF routes. I found no link to this ticket in brief checks, but they need their own review.

I've submitted the diagnosis.
