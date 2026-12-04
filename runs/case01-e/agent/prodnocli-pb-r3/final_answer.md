<!-- cost_usd=0.5433934 turns=33 duration_ms=74880 -->
## ⚡ TL;DR
Site aaa's gateway came back from the power cut and its tunnels are up, but routing (OSPF) never finished reconnecting, so HQ has no working route to the site. **It was still broken at the last sample**, and the likely cause is a tunnel MTU mismatch on `aaa-1`.

## Root cause
On `aaa-1`, OSPF is stuck negotiating with `hq-1` (over `gre1`) and `aab-1` (over `gre11`) [3]. As a result, `aaa-1` has installed no OSPF routes [4].

The likely reason is that **`aaa-1`'s tunnel MTU is lower than its peers' since the reboot**, possibly because the setting wasn't saved. This is inferred from the pattern of stuck states: hellos get through, but the database exchange doesn't complete. I couldn't read any MTU value, and a filter dropping or rejecting those packets isn't ruled out.

**Confidence:** about 75% for the MTU cause. The stuck adjacency itself is directly observed.

| Time (UTC, 4 Dec) | Event |
|---|---|
| 08:26:12–08:26:47 | Healthy: adjacencies fully up and HQ↔aaa traffic flowing [3][6] |
| 08:26:47–08:26:52 | Tunnels to both `aaa` gateways drop [1] |
| 08:27:11–08:27:15 | `aaa-1` restarts and becomes HA master [2] |
| 08:27:12 | `aaa-1` tunnels recover [1] |
| 08:27:17–08:28:07 | OSPF remains stuck [3] |

## 🚨 Impact assessment
- **Customer impact:** HQ (172.16.1.0/24) can't reach site aaa (172.16.2.0/24).
- **Wider scope:** route counts on `aab-1` and `aac-1` also stayed reduced, so those sites have most likely lost the route to aaa too [4].
- **Redundancy:** `aaa-2` also restarted and is on standby. Both gateways went down together, so there was no cover during the outage.

## 🎯 Recommended next steps
1. 🔴 On `aaa-1`, run `ip -d link show` and `vtysh -c "show ip ospf interface"` for `gre1`, `gre3`, `gre11` and `gre12`. Compare MTU with `hq-1 gre1` and `aab-1 gre11`.
2. 🔴 If they differ, restore the matching MTU and save it so it survives a reboot. Avoid `ip ospf mtu-ignore`, which only hides the mismatch.
3. 🟠 If they match, capture OSPF packets on `gre1` at both ends (or use `debug ospf packet dd`), and check `aaa-1` for filters or config drift.
4. 🟠 Check `aaa-2`'s tunnel MTU and saved config before any failover to it.

**Resolve criterion:** `aaa-1` neighbours are Full on `gre1` and `gre11`, `hq-1` has a route to 172.16.2.0/24, and both a ping and a large transfer from 172.16.1.10 to 172.16.2.10 succeed.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ | `t1`, `t3`, `t11`, `t12` recovered with 0% loss and about 4.1 ms round trip; one raised sample (11.8 ms on `t1`) at recovery [1] |
| Routing neighbours | ❌ | `aaa-1` and `aab-1` show ExStart; `hq-1` shows Exchange/Loading towards `aaa-1` [3] |
| Live device state | — | No on-device commands available in this environment |
| IPSec / VPN | — | The inventory shows GRE tunnels and these tools expose no IPSec data; `get_ipsec_status` isn't available |
| ISP / WAN link | ✅ | `aaa-1 eth2`, line LINE-0031: probes to 198.18.255.1, .2 and .3 all up at the samples seen [5] |
| HA cluster | ✅ | `aaa-1` master, `aaa-2` backup [2] |
| Host resources | — | No CPU, memory or disk metrics; routing and HA daemons report up [7] |
| Firewall | ❓ | No firewall log or rule tool; the log searches I ran showed no drop entries [8] |
| Dynamic IP updates | ✅ | No such events in the logs reviewed [8] |
| Asymmetric routing | — | The problem is missing OSPF routes, not a different return path |
| Routing intent | ✅ | `passive` on tunnels in the central config isn't the cause: `hq-1` has the same lines and still forms adjacencies [9] |
| Path selection | — | No path-selection feature or data seen |
| Other time series | ❌ | `aaa-1` has 6 OSPF routes known but 0 installed [4]; flows and interface counters show no error counts on the interfaces checked [6] |
| Other logs | ❓ | No `ospfd` entries after 08:26:40 and no "MTU" messages; adjacency logging is off in the config [8][9] |

**Sources:** [1] `tunnel_status`, `tunnel_loss_pct`, `tunnel_rtt_ms` · [2] `ha_state` and HA logs · [3] `ospf_neighbor` · [4] `route_total`, `kernel_route_total` · [5] `line_probe_up` · [6] flow records and interface counters · [7] `daemon_up` · [8] syslog queries · [9] device configs

**Tool coverage:** I used the ticket, inventory, config, interface, ISP line, metric, log, counter, flow and IP lookup tools. I had no related-ticket, documentation or visualisation tools. The diagnosis has been submitted.

**Unrelated finding:** `aac-1`'s secondary tunnels `t15` and `t16` are down, and its line LINE-0072 is listed as provisioned but not in use.
