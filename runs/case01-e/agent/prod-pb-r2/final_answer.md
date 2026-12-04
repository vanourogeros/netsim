<!-- cost_usd=0.672923 turns=54 duration_ms=111296 -->
**⚡ TL;DR:** Site aaa is still unreachable from HQ. After the power cut, the tunnels came back but routing on gateway `aaa-1` got stuck while rejoining its neighbours. I couldn't determine why.

## Root cause
The OSPF database exchange with `aaa-1`, the active gateway at site aaa, never completes. `aaa-1` shows `hq-1` and `aab-1` stuck in ExStart [1]. `hq-1` shows `aaa-1` in Exchange [2], and `aab-1` shows it in ExStart [3]. As a result, `hq-1` has no route to 172.16.2.0/24 [4].

| Time (UTC, 4 Dec) | Event |
|---|---|
| 08:26:47–08:26:52 | Tunnels to `aaa-1` and `aaa-2` go down [5] |
| 08:27:11 / 08:27:21 | `aaa-1` and `aaa-2` restart [6] |
| about 08:27:12 / 08:27:22 | Their tunnels recover [5] |
| 08:27:15 | `aaa-1` becomes HA master [6] |
| 08:28:11 | Adjacencies still not Full after about 55 s; after the earlier start, `gre11` was Full within about 8 s of `aaa-1` becoming master [6][7] |

**Likely mechanism (inferred):** `aaa-1` isn't receiving or accepting its neighbours' database description (DBD) packets, although their hellos get through. `aab-1` has the higher router ID, so its small first DBD should be enough to move `aaa-1` out of ExStart, and it doesn't. That means large-packet loss alone doesn't explain it.

**Underlying reason: not identified.** MTU is 1476 on the `aaa-1`, `hq-1` and `aab-1` tunnels [8]. A local packet filter on `aaa-1` or an `ospfd` fault after the reboot are untested candidates. These tools show no firewall rules or packet captures.

**Confidence:** 75% overall. The stuck adjacency and missing route are directly observed; why it is stuck is open. Only about a minute of post-recovery routing data exists.

## 🚨 Impact
- **Customer:** the site aaa LAN (172.16.2.0/24) can't be reached from HQ (172.16.1.0/24), and this is ongoing.
- **Other sites:** they are probably affected too, but I only confirmed the missing route on `hq-1`.
- **Not affected:** `hq-1` still has routes to the aab and aac LANs [4].

## 🎯 Next steps
1. 🔴 On `aaa-1`, run `tcpdump -vv proto ospf` on `gre1` and `gre11`. Check whether DBDs from 10.100.0.2 and 10.100.0.23 arrive, and what MTU they carry.
2. 🔴 On `aaa-1`, check `nft list ruleset` or `iptables -nvL` for drops of IP protocol 89 or GRE input. Enable `debug ospf packet dd` to see why DBDs are ignored.
3. 🟠 If there is no filter, save the evidence, restart OSPF on `aaa-1` and re-check the neighbours.
4. 🟠 If it's still stuck, do a controlled failover to `aaa-2` as a workaround. This is untested, because `aaa-2` is currently passive.

Don't add `ip ospf mtu-ignore` blindly, since no MTU mismatch is visible.

**Resolve criterion:** `hq-1` and `aab-1` show 10.255.0.3 as Full, `hq-1` installs 172.16.2.0/24 via `gre1`, and 172.16.2.10 answers from the HQ LAN.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ now | `t1`, `t3`, `t11`, `t12` up, 0% loss, about 4.1 ms; brief outage during the power cut [5] |
| Routing neighbours | ❌ | ExStart/Exchange [1][2][3] |
| Live device state | ❌ | `aaa-1` OSPF forwarding routes went from 15 to 0; its database holds only its own entry; `hq-1` holds only an expired copy of it [9] |
| IPSec / VPN | — | Overlay is GRE; no IPsec status tool is available here |
| ISP / WAN | ✅ | `aaa-1 eth2 — LINE-0031` probes to 198.18.255.1–.3 up [10] |
| HA | ✅ | `aaa-1` master, `aaa-2` backup; no neighbours to backup gateways is expected [6][11] |
| Host resources | — | No CPU, memory or disk metrics exist; FRR daemons on `aaa-1` are up [12] |
| Firewall | — | No firewall logs, rules or simulation available |
| Dynamic IP updates | ✅ | None seen in the `aaa-1` or `aaa-2` logs [6] |
| Asymmetric routing | — | The route toward aaa is missing altogether on `hq-1` |
| Routing intent | ✅ | `t1` and `t11` are in OSPF on both ends with matching cost and timers [8] |
| Path selection | — | None seen in the configs I read |
| Other metrics | ✅ | No errors or drops on `aaa-1` interfaces or `hq-1 gre1`; sampled flows to aaa are sparse and don't prove recovery [13] |
| Other logs | ✅ | No log entries mentioning MTU; logging detail is limited [14] |

**Tool coverage:** I used the ticket, inventory, config, interface, ISP line, metrics, counters, flows, logs and read-only router commands. I didn't need the IP owner lookup, and the frozen current time came with the ticket. There are no related-ticket, documentation or chart tools here.

**Unrelated:** `aac-1` secondary tunnels `t15` and `t16` are down. Its line `LINE-0072` is listed as provisioned but not in use.

**Sources**
1. `show ip ospf neighbor` and `neighbor detail`, `aaa-1`
2. Same commands, `hq-1`
3. Same commands, `aab-1`
4. `show ip route`, `hq-1`
5. `tunnel_status`, `tunnel_loss_pct`, `tunnel_rtt_ms`
6. Syslog for `aaa-1` and `aaa-2`
7. `ospf_neighbor` metric
8. `show ip ospf interface` and running configs, `aaa-1`, `hq-1`, `aab-1`
9. `route_total` on `aaa-1`; `show ip ospf database` on `aaa-1` and `hq-1`
10. `line_probe_up`
11. `ha_state`; `hq-2` neighbours; `aaa-2` running config
12. `daemon_up`; `show watchfrr`
13. Interface counters and flow records
14. Log search for "MTU"

I submitted the diagnosis.
