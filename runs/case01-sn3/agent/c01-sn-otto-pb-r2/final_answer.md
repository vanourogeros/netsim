<!-- cost_usd=0.8454184 turns=53 duration_ms=81703 -->
## ⚡ TL;DR
Site aaa is **still cut off**. The gateways recovered from the power cut, but aaa-1's tunnels came back with a smaller packet size limit (MTU) than its peers, so routing never re-established.

## Root cause
**aaa-1 `gre1`, `gre3`, `gre11` and `gre12` have MTU 1400**, while the matching peer interfaces checked on hq-1 (`gre1`) and aab-1 (`gre11`) use 1476 [1].

- OSPF from aaa-1 to hq-1 and aab-1 is stuck in ExStart. aaa-1 logs `Neighbor … MTU 1476 is larger than … MTU 1400`, repeating from 14:23:32Z [2].
- As a result, hq-1 has no route to 172.16.2.0/24, and aaa-1 has learned no remote routes [3].
- Both adjacencies reached Full on the earlier start at 14:22:13Z, and host1 → host2 had 0% loss from 14:22:20 to 14:23:00 [4].
- The outage began around 14:23:05Z, and FRR on aaa-1 restarted at 14:23:26Z [4].
- aaa-1 is still the active (VRRP master) gateway, so aaa-2 stays in backup with OSPF passive and doesn't take over [5].

I don't know **what set MTU 1400 at boot**. The central config I read for aaa-1 sets no MTU.

**Confidence: 96%** for the MTU mismatch.

## 🚨 Impact
- **Lost:** site aaa can't communicate with HQ or the other sites. Probes in both directions between host2 and all 15 other site hosts show 100% loss in the latest minute [6].
- **Not affected:** the one other pair I checked, host1 → host3, had 0% loss after the outage [6].
- **Status:** ongoing. The MTU values won't correct themselves from anything I saw.

## 🎯 Recommended next steps
1. 🔴 Set MTU 1476 on aaa-1 `gre1`, `gre3`, `gre11` and `gre12`, for example `ip link set dev gre1 mtu 1476`.
2. 🟠 Find the boot or provisioning step on aaa-1 that applies 1400 and fix it, or the next reboot may bring the fault back.
3. 🟠 If step 1 can't be done quickly, fail over to aaa-2, whose tunnels are at 1476. This is untested, so confirm its OSPF neighbors reach Full.
4. 🟡 Check hq-2 `eth2`, line LINE-0021. All three probe targets (198.18.255.1–.3) failed briefly twice, around 14:22:57 and 14:24:07, taking many hq-2 tunnels down with them [7]. This isn't the cause of this ticket.
5. 🟢 Check separately the hq-2 tunnels that are still down (`gre16`, `gre36`, `gre44`, `gre107`, `gre109`) [7].

**Resolve criterion:** aaa-1 shows hq-1 and aab-1 as Full, hq-1 has a route to 172.16.2.0/24, and host1 ↔ host2 probes show no loss. Then confirm with the customer from 172.16.1.0/24.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ now | aaa-1 and aaa-2 tunnel monitors are up; they dropped during the reboots. The monitors stay green despite the routing failure [8] |
| Routing neighbors | ❌ | aaa-1 is stuck in ExStart with hq-1 and aab-1 [2] |
| Live device state | ❌ | MTU 1400 on aaa-1; routes missing on hq-1 and aaa-1 [1][3]. aaa-1 daemons are back up |
| IPSec / VPN | ❓ | No IPSec status tool is available. aaa-1 logged one `charon … Network is unreachable` at 14:22:59, and hq-2 logged similar messages; I found no link to this fault |
| ISP / WAN | ✅ aaa, ⚠️ hq-2 | LINE-0031 (aaa-1 `eth2`) and LINE-0041 (aaa-2 `eth2`) probes recovered after reboot; hq-2 had two brief drops [7][8] |
| HA | ⚠️ | aaa-1 master, aaa-2 backup; no failover once aaa-1 returned [5] |
| Host resources | ❓ | No CPU, memory or disk metrics. `nf_conntrack: expectation table full` appears on aaa-1 and hq-2 |
| Firewall | ✅ | The aaa drop entries I read don't involve traffic between 172.16.1.0/24 and 172.16.2.0/24 |
| Dynamic IP updates | ✅ | None seen in the aaa-1 or aaa-2 logs |
| Asymmetric routing / routing intent | — | The route is missing altogether |
| Path selection | — | No path-selection data in these tools |
| Flows | ✅ | No sampled flows from 172.16.1.0/24 to 172.16.2.0/24 in 15 minutes; at 1-in-100 sampling this proves little |
| Interface counters | ✅ | No errors or drops on aaa-1 in the last 3 minutes |
| Other logs | ⚠️ | "No free leases" DHCP messages on aaa-1 and aaa-2 (also on hq-2); worth a separate look |

**Evidence sources**
1. `show interface` and `show ip ospf interface` on aaa-1, hq-1 and aab-1.
2. aaa-1 syslog and `show ip ospf neighbor`.
3. `show ip route` on hq-1 and aaa-1.
4. aaa-1 and hq-1 syslog (hq-1 dropped the neighbor at 14:23:13.5 on an 8 s dead timer), plus 10-second probe buckets.
5. `ha_state` metrics and `show running-config` on aaa-2.
6. Site-to-site probes.
7. hq-2 `line_probe_up` and `tunnel_status`.
8. `tunnel_status` and `line_probe_up` on aaa-1 and aaa-2.

**Coverage limits:** the logs and metrics I saw begin around 14:22Z, when the whole environment appears to have started, so there is no longer baseline. I had no tools for ticket history or documentation.

I submitted the diagnosis as **ongoing**. I made no changes to any device.
