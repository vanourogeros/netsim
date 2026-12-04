<!-- cost_usd=0.5333179 turns=36 duration_ms=73155 -->
**⚡ TL;DR:** Site aaa is still unreachable: after the power cycle the tunnels came back, but routing (OSPF) on `aaa-1` is stuck, most likely because of a tunnel MTU mismatch.

## Root cause
OSPF on the active gateway `aaa-1` has not re-formed since its reboot at 08:27:11 UTC [1]. As of 08:28:07:

| Link | `aaa-1` state | Peer state |
|---|---|---|
| `gre1` to `hq-1` | ExStart | `hq-1`: Exchange [2] |
| `gre11` to `aab-1` | ExStart | `aab-1`: ExStart [2] |

`aaa-1` has no OSPF routes installed in its forwarding table, down from 15 before the outage [3].

**Likely reason (inferred):** the tunnel MTU on `aaa-1` is now smaller than on its peers, so it rejects their database description packets. The state pattern fits this, but I couldn't read the live MTU, no log mentions it, and the intended config sets none [4]. Filtering of OSPF packets on `aaa-1` isn't ruled out.

**Confidence:** 75%. The stuck adjacency is directly measured; the MTU explanation is not.

## 🚨 Impact
- **HQ to site aaa:** the customer can't reach 172.16.2.0/24 from 172.16.1.0/24. `hq-1` lost OSPF routes at 08:26:52 and hasn't regained them [3].
- **Other sites:** the direct `aab-1` to `aaa-1` routing is also stuck [2]. `aac` probably can't reach `aaa` either, which I infer from the topology.
- **Still ongoing:** yes. The stuck state had lasted only about 50 seconds at the last sample, but earlier adjacencies formed within about 10 seconds.

## 🎯 Next steps
1. 🔴 On `aaa-1`, run `ip -d link show` for `gre1`, `gre3`, `gre11` and `gre12`, plus `show ip ospf neighbor`. Compare the MTUs with the peer tunnels on `hq-1`, `hq-2`, `aab-1` and `aab-2`.
2. 🔴 If they differ, correct the MTU on `aaa-1` and make it persist across reboots.
3. 🟠 If they match, capture OSPF (IP protocol 89) on `aaa-1` `gre1`, enable OSPF packet debugging, and check for local filters.
4. 🟠 Check the same MTUs on `aaa-2`, which also restarted. Fail over to it as a temporary workaround only if they are correct.

`ip ospf mtu-ignore` is only a stopgap, since large packets could still be dropped.

**Resolve criterion:** `gre1` and `gre11` show Full, OSPF routes are back on `aaa-1`, and 172.16.1.0/24 can reach 172.16.2.10.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ now (❌ during outage) | `t1`–`t4` and `t11`–`t14` went down at 08:26:52 and recovered by 08:27:22. `aaa-1` tunnels show 0% loss and about 4.1 ms round trip [5] |
| Routing neighbors | ❌ | Stuck in ExStart/Exchange [2] |
| Live device state | — | No on-device command tool is available |
| IPSec / VPN | — | No IPsec tool, including `get_ipsec_status`; the inventory shows GRE tunnels [4] |
| ISP / WAN | ✅ | `aaa-1` `eth2`, line LINE-0031: probes to 198.18.255.1–3 stayed up at every sample [6] |
| HA cluster | ✅ | `aaa-1` is master again since 08:27:15; `aaa-2` is backup [1] |
| Host resources | — | No CPU, memory or disk metrics exist |
| Firewall | — | No firewall logs or rule tools are available |
| Dynamic IP updates | ✅ | None seen in the `aaa-1` logs [1] |
| Asymmetric routing | — | No path tool; the missing OSPF routes already explain the loss of reachability |
| Routing intent | ✅ | `t1` and `t3` are configured in OSPF area 0 [4] |
| Path selection | — | None found in the config or metrics |
| Interface counters | ✅ | No errors or drops on `aaa-1`, or on `hq-1` `gre1` [7] |
| Flows | ❓ | I saw no HQ to aaa flows after the 08:27:06 ping; with 1-in-100 sampling this proves nothing either way [8] |
| Other logs | ✅ | No MTU messages since 08:26:45 [9] |

**Sources:**
1. `aaa-1` and `aaa-2` syslog, and `ha_state`
2. `ospf_neighbor`
3. `route_total` and `kernel_route_total`
4. Device configs and interfaces
5. `tunnel_status`, `tunnel_loss_pct` and `tunnel_rtt_ms`
6. `line_probe_up`
7. Interface counters
8. Flow records
9. Log search for "MTU"

**Tool coverage:** I used the ticket, inventory, config, ISP line, metric, counter, flow and log tools. The IP owner lookup and clock weren't needed. I had no ticket history or documentation search.

**Unrelated findings:**
- `aac-1` tunnels `t15` and `t16` are down on the unused line LINE-0072.
- The intended configs mark tunnel interfaces as OSPF passive although adjacencies do form, so compare them with the running config.
- Telemetry starts only around 08:26, so the pre-outage baseline is very short.

I submitted the diagnosis.
