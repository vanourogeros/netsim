<!-- cost_usd=0.8654287 turns=55 duration_ms=82732 -->
**⚡ TL;DR:** Site aaa is still cut off. After the power outage, aaa-1 came back with the wrong tunnel packet size (MTU), so routing with HQ never completes.

## Root cause
**aaa-1 `gre1`, `gre3`, `gre11` and `gre12` have MTU 1400**, while hq-1's tunnels are 1476 [1][2].
- OSPF is stuck in ExStart on `gre1` (to hq-1, which shows Exchange) and on `gre11` (to aab-1). The logs repeatedly say "MTU 1476 is larger than … 1400" [3][4].
- As a result, aaa-1 has no remote OSPF routes and hq-1 has no route to 172.16.2.0/24 [5].

**Timing (UTC):**

| Time | Event |
|---|---|
| 14:22:13 | The aaa-1 adjacencies reach Full [3] |
| about 14:23:05 | Onset (power loss) |
| 14:23:13 | hq-1 and aab-1 drop their adjacencies [4] |
| 14:23:26 | aaa-1 boots |
| 14:23:32 | First MTU warning [3] |
| 14:23:36 | aaa-2 boots |

**Confidence: 95%.** The mismatch and stuck adjacencies are directly observed. That the MTU was correct before the outage is inferred from the earlier Full state. I don't know why it came back as 1400.

## 🚨 Impact
- **Lost:** all 15 probe sources, including HQ, had 100% loss to host2 at aaa in the latest minute [6].
- **Unaffected:** HQ to the other 14 sites showed 0% loss, with latency of about 8–10 ms [6].
- **Why the gateway "looks fine":** daemons and the WAN line are up, and the `gre1` and `gre11` tunnel monitors show up [7].

## 🎯 Next steps
1. 🔴 On aaa-1, run `ip link set dev gre1 mtu 1476`, and the same for `gre3`, `gre11` and `gre12`.
2. 🟠 Find the boot or interface setting on aaa-1 that applies 1400 and correct it, or the fault may return at the next reboot.
3. 🟠 If step 1 can't be done now, consider a controlled failover to aaa-2, whose tunnels are 1476 [8]. Confirm it forms OSPF adjacencies once it is master.
4. 🟠 Separately, check hq-2 `eth2` (LINE-0021). It dropped at about 14:22:57 and 14:24:07, roughly 10 s each time [9]. This also explains the flapping on the aaa tunnels toward hq-2.
5. 🟡 Check why hq-2 `gre36`, `gre44`, `gre107` and `gre109` are down [10]. `gre16` also reports down and `gre34` slow. I did not find the cause.

**Resolve criterion:** OSPF is Full on aaa-1 `gre1` and `gre11`, hq-1 has a route to 172.16.2.0/24, and host1 to host2 shows 0% loss.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ❌ | aaa-1 tunnels recovered after boot; `gre3` still flaps with the hq-2 line [7] |
| Routing neighbors | ❌ | ExStart on aaa-1; BGP not seen in any config checked [4] |
| Live device state | ❌ | aaa-1 daemons are up, but remote routes are missing [5] |
| IPSec/VPN | ❓ | No IPSec status tool here; I saw one aaa-1 `charon` "Network is unreachable" log at 14:22:59, and the tunnels in use are GRE |
| ISP/WAN | ❌ | aaa-1 LINE-0031 probes recovered after boot (targets 198.18.255.1–.3); hq-2 LINE-0021 flaps [9] |
| HA | ✅ | aaa-1 is master again. aaa-2 and hq-2 are backups with passive tunnels, which matches other backups [8] |
| Host resources | — | No CPU or memory metrics; hq-2 `/var/log` is at 86%, unrelated |
| Firewall | ✅ | No drops for HQ-to-aaa LAN traffic seen in the aaa logs reviewed |
| Dynamic IP updates | ✅ | None seen in the aaa-1, aaa-2 or hq-2 logs reviewed |
| Asymmetric routing / routing intent | — | There is no learned route between the two sites in either direction |
| Path selection | — | No path-selection data or tool available |
| Flows | ❓ | No HQ-to-aaa flow records in the last 3 minutes |
| Related tickets and documentation | — | No tools for these here |

**Sources:**
1. `show interface` on aaa-1
2. `show interface` on hq-1
3. aaa-1 syslog
4. `show ip ospf neighbor` on aaa-1, hq-1 and aab-1, plus hq-1 and aab-1 logs
5. `show ip route` on aaa-1 and hq-1
6. Site-to-site probes
7. aaa-1 `tunnel_status`, `daemon_up` and `line_probe_up`
8. aaa-2 interfaces and config, `ha_state`, `ospf_neighbors_total`
9. hq-2 `line_probe_up` and `eth2` counters
10. hq-2 interfaces and `tunnel_status`

I submitted the diagnosis as **ongoing**. I changed nothing on any device.
