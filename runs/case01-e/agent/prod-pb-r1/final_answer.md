<!-- cost_usd=0.6647997 turns=58 duration_ms=110934 -->
## ⚡ TL;DR
Site aaa is **still cut off**. The gateway came back from the power outage and its tunnels look healthy, but OSPF routing never finishes re-forming, so HQ has no route to the site.

## Root cause
After rebooting, `aaa-1` became VRRP master [1], but its OSPF adjacencies stalled during database exchange:

| Link | State on `aaa-1` | State on the peer |
|---|---|---|
| `aaa-1` gre1 ↔ `hq-1` | ExStart | Exchange, retransmitting [2][3] |
| `aaa-1` gre11 ↔ `aab-1` | ExStart | ExStart [4] |

- **Effect:** `hq-1` has no route to 172.16.2.0/24 [5]. `aaa-1` has no OSPF route to 172.16.1.0/24 [6]. Both fall back to their ISP default route.
- **Likely mechanism (inferred):** hellos get through, but database packets are being lost or rejected toward or on `aaa-1`. I couldn't confirm why, as I had no packet capture or firewall view.

**Timing (UTC, 2026-12-04):** the adjacencies were Full until at least 08:26:47 [7]. `aaa-1` booted at 08:27:11 and became master at 08:27:15 [1]. It has been stuck since about 08:27:16. That is only about 55 s of observation, against roughly 10 s or less to reach Full at the earlier startup.

**Confidence:** 65%. The routing failure is directly observed; the reason the exchange fails is not.

## 🚨 Impact Assessment
- **Customer:** HQ (172.16.1.0/24) cannot reach site aaa (172.16.2.0/24).
- **Scope:** with no working adjacency on `aaa-1`, its routes to the other remote sites are missing too.
- **Redundancy:** `aaa-2` also restarted and is in backup, so it has not taken over [8].

## 🎯 Recommended Next Steps
1. 🔴 Capture OSPF (IP protocol 89) on `aaa-1` gre1, gre11 and eth2, and on `hq-1` gre1, to see where the database packets are lost.
2. 🔴 On `aaa-1`, check nftables/iptables and boot-time changes affecting OSPF or GRE. Run `debug ospf packet dd detail` to find any rejection reason.
3. 🟠 Test the effective MTU with don't-fragment pings over gre1 and gre11, in both directions.
4. 🟠 If there's no quick fix, capture the evidence, then fail VRRP over to `aaa-2` with change approval. I haven't verified that its adjacencies will form.
5. 🟡 If still stuck after the packet path checks out, restart `ospfd` on `aaa-1`.

**Resolve criterion:** both adjacencies show Full, each side has the other's LAN route, and the customer confirms access from 172.16.1.0/24. No third-party escalation is warranted on current evidence.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ | `aaa-1` t1, t3, t11 and t12 up with 0% loss, about 4.1 ms RTT (one 11.8 ms sample on t1 at boot) [9] |
| Routing neighbors | ❌ | Stuck in ExStart/Exchange [2][3][4] |
| Live device state | ❌ | FRR daemons up; LAN routes missing [5][6][10] |
| IPSec / VPN | — | Overlay is GRE; no IPsec tool available |
| ISP / WAN | ✅ | LINE-0031 probes to 198.18.255.1, .2 and .3 up; they don't test OSPF exchange [11] |
| HA cluster | ✅ | `aaa-1` master, `aaa-2` backup [1][8] |
| Host resources | — | No CPU, memory or disk metrics exposed |
| Firewall | ❓ | No firewall tool or drop logs available; an MTU log search returned nothing |
| Dynamic IP | — | No such events in the `aaa-1` or `aaa-2` logs |
| Asymmetric routing | — | No route exists between the sites, so there are no two paths to compare |
| Routing intent | ✅ | `aaa-1` running config has the right area, costs, timers and network type [12] |
| Path selection | — | No path-selection data exposed |
| MTU / interfaces | ✅ | GRE MTU is 1476 on `aaa-1`, `hq-1` and `aab-1`; effective path MTU untested [13] |
| Other metrics and logs | ❌ | `aaa-1` OSPF routes in the forwarding table went from 15 to 0 [14] |

**Sources:** all from `aaa-1` unless named.
[1] syslog and `ha_state`
[2] `show ip ospf neighbor`
[3] `hq-1` neighbor detail
[4] `aab-1` neighbor detail
[5] `hq-1` `show ip route`
[6] `show ip route`
[7] `ospf_neighbor`
[8] `aaa-2` `ha_state` and logs
[9] `tunnel_status`, `tunnel_loss_pct`, `tunnel_rtt_ms`
[10] `show watchfrr`
[11] `line_probe_up`
[12] `show running-config`
[13] `show interface` on the three gateways
[14] `route_total`

**Config note:** the central config marks tunnels `ip ospf passive`, including on `hq-1`, whose running config doesn't. This looks like the standby default that the HA master removes, so I don't consider it the cause.

**Tool coverage:** I used inventory, metrics, logs, flows, interface counters, ISP lines, config and read-only router commands. Related-ticket search, documentation, IPsec status (including the requested `get_ipsec_status`) and chart display tools aren't available here.

The diagnosis has been submitted.
