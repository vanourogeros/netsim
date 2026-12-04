<!-- cost_usd=0.5990118999999999 turns=42 duration_ms=76571 -->
## Ticket summary: site aaa unreachable from HQ

**The problem was still present at 08:28:11 UTC.** `aaa-1` came back at 08:27:11 and became VRRP master at 08:27:15, but its OSPF adjacencies never reached Full. That leaves only about a minute of observation, so re-check before acting. Before the outage, the same adjacencies came up within seconds.

### What's wrong
| Link | State on `aaa-1` | State on the peer |
|---|---|---|
| `gre1` to `hq-1` | ExStart | `hq-1` shows Exchange |
| `gre11` to `aab-1` | ExStart | `aab-1` shows ExStart |

- **Effect:** `aaa-1` has only connected routes and its ISP default. `hq-1` has no route to 172.16.2.0/24, so traffic from 172.16.1.0/24 can't reach the site.
- **Likely mechanism:** hellos get through, but `aaa-1` appears not to receive, or to reject, the peers' database description (DBD) packets. This is inferred from the neighbor states; I had no packet capture.
- **Root cause:** not established. Possible causes are filtering of OSPF packets on `aaa-1` or its underlay path, a size-dependent drop, or `ospfd` stuck after the restart.

### Checked and not the cause
- The ISP line probes are up, and `aaa-1`'s tunnels show 0% loss (small probes only).
- GRE MTU is 1476 on `aaa-1`, `hq-1` and `aab-1`, and `aaa-1` shows no interface errors or drops.
- There are no neighbors toward `hq-2` or `aab-2` because those are backup gateways with passive tunnels. The same applies to `aaa-2`.

### Next steps
1. Confirm the adjacencies are still stuck.
2. Capture OSPF (IP protocol 89) on `aaa-1` `gre1` and `eth2` and on `hq-1` `gre1`, with OSPF DBD debugging enabled on `aaa-1`.
3. Check `aaa-1`'s firewall rules and kernel MTU, and run don't-fragment pings of increasing size across tunnels t1 and t11.
4. If the packets arrive but are ignored, restart `ospfd` on `aaa-1` (needs change approval).
5. For quicker restoration, consider a controlled VRRP failover to `aaa-2`, then verify its adjacencies reach Full. It isn't proven that the fault is limited to `aaa-1`.

**Unrelated:** `aac-1`'s secondary tunnels (t15, t16) are down, and its line LINE-0072 is listed as provisioned but not in use.

I submitted the diagnosis with confidence 0.65.
