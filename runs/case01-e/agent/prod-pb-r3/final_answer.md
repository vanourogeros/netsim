<!-- cost_usd=0.7763463000000002 turns=52 duration_ms=113152 -->
## ⚡ TL;DR
Site aaa is **still cut off from HQ**. After the power outage, the gateway and tunnels came back, but routing on `aaa-1` is stuck and never learns any remote networks. I couldn't confirm why it's stuck.

## Root cause
On the active gateway `aaa-1`, OSPF never finishes exchanging its database with its neighbors (all times UTC, 2026-12-04):

| Time | Event |
|---|---|
| about 08:26:47–52 | Outage: `aaa-1` stops reporting and its peers see the tunnels drop [1][2] |
| 08:27:11–15 | `aaa-1` boots, its daemons and tunnels come up, and it becomes VRRP master [3] |
| 08:27:21 | `aaa-2` boots and stays backup [3] |
| 08:27:17 onwards | `aaa-1` is stuck in ExStart with `hq-1` (gre1, t1) and `aab-1` (gre11, t11); `hq-1` shows Exchange [4][5] |

- **Effect:** `aaa-1` has no OSPF routes in its forwarding table, down from 15, and `hq-1` has no route to 172.16.2.0/24 [6][7].
- **Where it fails (inferred):** `hq-1` has received `aaa-1`'s database description (DBD) packets. `aaa-1` is not receiving or not accepting the replies and the peers' DBDs, although hellos still arrive.
- **Not established:** the reason. An MTU mismatch carried inside the DBD packets or a local filter on `aaa-1` would both fit. The tunnel MTU shows 1476 on `aaa-1`, `hq-1` and `aab-1` [8], and I saw no MTU or drop log.

**Confidence: 65%.** The stuck adjacency as the cause of the outage is directly observed; why it is stuck is not. It has also only been watched for about a minute since the reboot.

## 🚨 Impact assessment
- **Customer:** HQ (172.16.1.0/24) cannot reach site aaa (172.16.2.0/24). With no learned routes on `aaa-1`, site aaa has also lost its routed path to the other sites.
- **Traffic:** tunnel traffic on `aaa-1` was about 32 Mbps just before the outage and is only control chatter now [9].
- **Status:** ongoing.

## 🎯 Recommended next steps
1. 🔴 Capture OSPF on `aaa-1` gre1 and gre11 (`tcpdump -ni gre1 -vv proto 89`) and on `hq-1` gre1. Check that DBD packets arrive and compare their MTU field.
2. 🔴 On `aaa-1`, check `nft list ruleset`, `iptables-save` and `ip -d link show` for gre1, gre11 and eth2. Enable `debug ospf packet dd detail`.
3. 🟠 Fix what those show, then reset the adjacencies. Don't use `ip ospf mtu-ignore` unless a mismatch is confirmed.
4. 🟠 If service is needed first, save the evidence and then fail VRRP over from `aaa-1` to `aaa-2`. This is untested since the reboot, so verify neighbors and routes straight away.

**Resolve criterion:** the active aaa gateway shows Full neighbors, `hq-1` has an OSPF route to 172.16.2.0/24, and 172.16.1.10 reaches 172.16.2.10.

**Escalation:** the fault is still live, so hand it to whoever can run commands on `aaa-1`. I found no named internal team, and nothing points to the ISP.

**Evidence package:** outage from about 08:26:47; `aaa-1` adjacencies to `hq-1` and `aab-1` stuck since 08:27:17. Its tunnels show 0% loss at about 4.1 ms, apart from one 11.8 ms sample on t1 at boot [10]. All three probes on LINE-0031 (198.18.255.1–.3) stayed up [11].

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ | All four `aaa-1` tunnels up after boot with 0% loss [10]; the earlier drop matches the outage [2] |
| Routing neighbors | ❌ | ExStart/Exchange stuck [4][5]. `hq-2` and `aab-2` are backups with no neighbors expected |
| Live device state | ❌ | Only connected and default routes; OSPF database holds just its own entry [6] |
| IPSec / VPN | — | `get_ipsec_status` isn't available here; the configured tunnels are GRE |
| ISP / WAN | ✅ | `aaa-1` eth2, LINE-0031: all probes up [11] |
| HA cluster | ✅ | `aaa-1` master, `aaa-2` backup [3][12] |
| Host resources | — | No CPU, memory or disk metrics exist |
| Firewall | — | No firewall tool or logs; a local filter on `aaa-1` is **not** ruled out |
| Dynamic IP updates | ✅ | None seen in `aaa-1` logs [3] |
| Asymmetric routing | — | There is no OSPF route between HQ and aaa to compare |
| Routing intent | ✅ | Running OSPF settings are consistent. "Passive" on tunnels in the central config appears to be the backup default [8][13] |
| Path selection | — | No path-selection data in this environment |
| Other time series | ❌ | OSPF routes in `aaa-1`'s forwarding table went from 15 to 0 [7] |
| Other logs | ✅ | Daemons started cleanly; no OSPF error on `aaa-1` [3] |

**Tool coverage:** I used inventory, configuration, metrics, logs, interface counters, flows and read-only router commands. Ticket history, documentation and visualization tools weren't available.

**Unrelated findings**
- `aac-1`'s secondary tunnels t15 and t16 are down; its eth3 line, LINE-0072, is listed as not in use.
- Pushing the central config unchanged to an active gateway would likely make its tunnels passive and stop its adjacencies.

I submitted the diagnosis once, with the same conclusion.

**Sources**
1. `query_interface_counters`, `aaa-1`
2. `tunnel_status`, all devices
3. `query_logs`, `aaa-1` and all devices
4. `show ip ospf neighbor` and `neighbor detail` on `aaa-1`, `hq-1`, `aab-1`
5. `ospf_neighbor` metric
6. `show ip route` and `show ip ospf database` on `aaa-1` and `hq-1`
7. `route_total`, `aaa-1`
8. `show ip ospf interface` and `show running-config` on the gateways
9. `query_interface_counters`, `aaa-1` gre1
10. `tunnel_loss_pct` and `tunnel_rtt_ms`, `aaa-1`
11. `line_probe_up`
12. `ha_state`
13. `get_device_config`, `aaa-1` and `hq-1`
