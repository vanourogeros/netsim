<!-- cost_usd=0.9283248000000001 turns=60 duration_ms=110552 -->
I've just submitted the diagnosis and it was accepted; I'm now writing your summary.

## Ticket summary: applications not reachable

**Status: still ongoing at 08:28:11 UTC.** Confidence is about 0.7. I'm fairly confident about where the fault is, less so about why.

**Where:** `aaa-1`, the active gateway at site `aaa` (LAN 172.16.2.0/24). The ticket names no customer or site, so I linked it to the `hq`/`aaa`/`aab`/`aac` network because I found a matching live outage there. I didn't examine every site in the fleet in depth.

**What happened (UTC):**

| Time | Event |
|---|---|
| About 08:26:47 | `aaa-1` telemetry stops, and `hq-1` sees its tunnels to `aaa-1` and `aaa-2` go down shortly after |
| 08:27:11 and 08:27:21 | Services on `aaa-1`, then `aaa-2`, start again, apparently after an unclean stop; cause unknown |
| 08:27:15 | `aaa-1` becomes VRRP master again |
| 08:27:17 to 08:28:07 | OSPF from `aaa-1` to `hq-1` and `aab-1` never reaches Full |

**Effect:**
- `aaa-1` has no OSPF routes in its forwarding table.
- `hq-1`, `aab-1` and `aac-1` each lost 4 OSPF routes and haven't regained them.
- Tunnels, IKE, the ISP line probes and the routing daemons on `aaa-1` all report healthy.
- VRRP therefore doesn't fail over to `aaa-2`.

**Likely cause (inferred):** a tunnel MTU mismatch on `aaa-1`, based on the pattern of stuck OSPF states. A filter dropping OSPF database packets could look similar. I couldn't see the running config or MTU values, and found no MTU log message.

**Next steps:**
1. Compare the MTU on `gre1`, `gre3`, `gre11`, `gre12` and `eth2` of `aaa-1` with the peer ends. Check `show ip ospf neighbor`, and capture OSPF traffic on `gre1`.
2. Fix the mismatch or filter, then confirm the adjacencies reach Full and the `aaa` LAN route returns.
3. As a workaround, you could fail over to `aaa-2`, but check its MTU and filters first.
4. Find out why both `aaa` gateways restarted, including any change or automation job on our side.
5. Confirm with the customer that affected users involve site `aaa`, and when it started. They say "since a while", but the failure I found began only about 75–85 seconds before the ticket was opened.

**Not the cause:** `aac-1`'s secondary line (LINE-0072) and its tunnels are down, but the line is listed as provisioned and not in use, and the primary tunnel to `hq-1` is up. I saw nothing linking the fleet-wide log warnings to this outage.
