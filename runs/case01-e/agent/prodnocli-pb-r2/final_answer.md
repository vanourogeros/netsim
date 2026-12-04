<!-- cost_usd=0.499347 turns=26 duration_ms=66178 -->
Diagnosis submitted and accepted; I'm now writing up the summary for the engineer on duty.

## ⚡ TL;DR
Site aaa is back after the power cut and its tunnels are up, but OSPF routing never recovered, so **the site is still unreachable**. The likely cause is an MTU mismatch on aaa-1's tunnels.

## Root cause
Since aaa-1 rebooted, its OSPF adjacencies to hq-1 (`gre1`) and aab-1 (`gre11`) have been stuck in database exchange [1]. The pattern points to aaa-1's tunnel MTU being lower than its peers'. I inferred this and **did not read any MTU value**.

**Confidence: 80%**

| Time (UTC, 2026-12-04) | Event |
|---|---|
| 08:26:12–08:26:47 | Healthy: aaa-1 had both adjacencies Full and 15 OSPF routes installed [1][2] |
| ~08:26:47–08:26:52 | aaa tunnels went down (power outage) [3] |
| 08:27:11–08:27:22 | aaa-1 and then aaa-2 restarted, and their tunnels came back [3][4] |
| 08:27:15 | aaa-1 became HA master again [4] |
| 08:27:17 to 08:28:07 (last sample) | aaa-1 in ExStart on both links; hq-1 in Exchange/Loading, aab-1 in ExStart; aaa-1 has no OSPF routes installed [1][2] |

## 🚨 Impact
- **Customer:** HQ (172.16.1.0/24) cannot reach site aaa (172.16.2.0/24). The other sites also lost OSPF routes [2], so they are very likely cut off from it too.
- **Status:** still broken at 08:28. There is only about a minute of data since the reboot.

## 🎯 Next steps
1. 🔴 Compare `ip link show` and `show ip ospf interface` for aaa-1 `gre1` and `gre11` against hq-1 `gre1` and aab-1 `gre11`. Check `gre3` and `gre12` on aaa-1 too.
2. 🔴 If they differ, set aaa-1's tunnel MTU to match its peers and make it persist across reboots.
3. 🟠 Check aaa-2 `gre2`, `gre4`, `gre13` and `gre14` before relying on failover. It was power-cycled too, and as standby it would not show this fault.
4. 🟡 If the MTUs match, capture OSPF database description packets on aaa-1 `gre1` and look for filtering.

**Resolve criterion:** both adjacencies are Full, hq-1 has a route to 172.16.2.0/24, and a TCP transfer from 172.16.1.10 to 172.16.2.10 succeeds.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ | aaa-1 tunnels t1, t3, t11 and t12 recovered, with 0% loss and about 4.1 ms RTT now [3] |
| Routing neighbors | ❌ | Adjacencies stuck short of Full [1] |
| Live device state | — | No on-device command tool available |
| IPSec / VPN | — | Overlay interfaces are GRE; no IPSec tool or metric available |
| ISP / WAN | ✅ | aaa-1 `eth2` (LINE-0031) reaches 198.18.255.1–3; aaa-2 `eth2` (LINE-0041) also up [5] |
| HA cluster | ✅ | aaa-1 is master, aaa-2 backup [6] |
| Host resources | — | No CPU, memory or disk metrics; routing and HA daemons are up [7] |
| Firewall | ❓ | No firewall tool, and no firewall entries in the collected logs [4] |
| Dynamic IP updates | ✅ | No such events in the logs [4] |
| Asymmetric routing | — | No OSPF route to site aaa to compare in either direction |
| Routing intent | ✅ | Intended config for aaa-1 and hq-1 is consistent on t1 for area, network type, timers and cost; it lists no MTU [8] |
| Path selection | — | None seen in the configs I read |
| Interface counters | ✅ | No errors or drops on aaa-1; hq-1 `gre1` also clean [9] |
| Flows | ❌ | HQ-to-aaa traffic was seen before the outage; afterwards no flows from the aaa subnet appear [10] |

**Sources:** [1] `ospf_neighbor` · [2] `route_total`, `kernel_route_total` · [3] `tunnel_status`, `tunnel_loss_pct`, `tunnel_rtt_ms` · [4] syslog · [5] `line_probe_up` · [6] `ha_state` · [7] `daemon_up` · [8] device configs · [9] interface counters · [10] flow records

**Tool coverage:** I used the ticket, inventory, config, interface, ISP line, metric, log, counter and flow tools. I skipped IP ownership lookup because the inventory already identified the subnets. This environment has no related-ticket, documentation or visualization tools.

**Unrelated finding:** aac-1's secondary tunnels t15 and t16 are down, and its `eth3` (LINE-0072) probes fail. That line is listed as provisioned but not in use.

**Escalation:** none to a third party, since the ISP lines look healthy. Whoever can access the devices should do the MTU check now.
