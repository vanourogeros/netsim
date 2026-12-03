<!-- cost_usd=0.9970482 turns=63 duration_ms=132206 -->
## ⚡ TL;DR
**Site `aab` is still cut off.** `aab-1` kept restarting, which triggered the alert, and `aab-2` couldn't cover because its routing daemon is dead. `aab-1` is master again, but a deny-all route filter stops it forwarding any traffic to other sites.

## Root cause
All times are UTC on 2026-12-03.

1. **Why you got the ticket: `aab-1` restarted three times.** It went silent at about 14:27:07, 14:27:47 and 14:28:27, and came back at 14:27:22, 14:28:02 and 14:28:42 [1]. There are no shutdown logs, and the last two boots found stale keepalived PID files, which points to unclean restarts. `aab-2` took over as master each time, and `aab-1` took the role back after booting. The third takeover (14:28:30.7) matches the ticket, opened at 14:28:32. What triggers the restarts is **not visible** in telemetry.
2. **Why failover failed: `ospfd` on `aab-2` died at 14:28:12.** Restarts failed at 14:28:17 and 14:29:22, and the next retry was still pending [2]. When `aab-2` became master at 14:28:30 it had no OSPF routes, and probes from `host3` to `host1` lost 100% from 14:28:30 to 14:28:50 [3].
3. **Why it's down now: a deny-all route filter on `aab-1`.** The config has `route-map RM-OSPF-IN deny 10` applied through `ip protocol ospf route-map RM-OSPF-IN` [4].
   - OSPF routes in the forwarding table (FIB) went from 117 to 0 between 14:29:00 and 14:29:05, and loss has been 100% since 14:29:05 [3][5].
   - It still holds 123 OSPF routes in its routing table (RIB), and its two active neighbours are Full [5].
   - The filter is also in the central config [4]. It was not taking effect right after the 14:28:42 boot, when routes installed normally. I found no log showing who applied it or when.

**Confidence: 90%.** The filter and the dead daemon are confirmed directly on the devices. The restarts are inferred from boot logs and telemetry gaps, and their cause is unknown.

## 🚨 Impact Assessment
- **Now:** the `aab` LAN (172.16.3.0/24) has no connectivity with other sites. `host1` loses 100% to `host3` but 0% to the other probed sites (from 14:29:00) [3].
- **Earlier:** there were short interruptions around each restart. On the `host3` to `host1` path, loss occurred at about 14:27:05–14:27:15, 14:27:45–14:28:00, 14:28:05–14:28:15 and 14:28:25–14:28:55 [3].
- **Redundancy:** none usable. If `aab-1` restarts again, `aab-2` can't carry site traffic.
- **Not measured:** internet access from the site.
- **Baseline:** logs start around 14:26:29, so I can't say anything about earlier behaviour.

## 🎯 Recommended Next Steps
1. 🔴 **Critical:** on `aab-1`, remove `ip protocol ospf route-map RM-OSPF-IN` and the route-map. Remove it from the central config too, so it isn't re-applied. Confirm OSPF routes are back in the FIB and `host3` probes pass.
2. 🔴 **Critical:** don't fail over to `aab-2` as a workaround. Recover its `ospfd` first: find why it exited and why it won't start, then confirm Full neighbours and installed routes.
3. 🟠 **High:** check console, power or hypervisor logs for `aab-1` at the three restart times. No fourth restart had occurred by 14:29:37, although the earlier 40 s rhythm would have put one near 14:29:07. That doesn't show the problem is fixed.
4. 🟡 **Medium (separate issue):** check `hq-2` `eth2` (line LINE-0021). It dropped twice, around 14:27:20 and 14:28:25, taking down that gateway's working tunnels and line probes [6]. `hq-2` is the HQ standby, and I don't attribute the `aab` outage to it.

**Resolve criterion:** `aab-1` forwards with OSPF routes installed, probes pass both ways, `aab-2` has `ospfd` up with Full neighbours, and the cause of the restarts is identified and fixed.

**Escalation:** the fault is still live, so hand it to someone who can change these devices now. The tools name no internal queue or provider contact.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ now / ❌ earlier | All four `aab-1` tunnels are up with 0 status since 14:28:45, and `aab-2`'s were up at the end of the window. Brief drops to `hq-2` line up with its `eth2` drops [6][7] |
| Routing neighbours | ❌ | `aab-1` is Full with `hq-1` and `aaa-1`; `aab-2` lost both when `ospfd` died [2][5]. No BGP seen in the configs reviewed |
| Live device state | ❌ | `aab-1` has 0 OSPF routes in the FIB; `aab-2` reports "ospfd is not running" [2][5] |
| IPSec / VPN | ❓ | No IPSec status tool is available here. I saw some `charon` "Network is unreachable" log lines but no session state |
| ISP / WAN | ✅ `aab` / ❌ `hq-2` | LINE-0051 (`aab-1` `eth2`) and LINE-0061 (`aab-2` `eth2`) probes to 198.18.255.1–.3 stayed green in the samples [7] |
| HA cluster | ❌ | Repeated master/backup changes; `aab-1` has been master since 14:28:46 [1] |
| Host resources | ❓ | No CPU or memory metrics. `/var/log` is 86–89% on the `aab` nodes, and similar warnings and "conntrack expectation table full" appear on other sites [8]. I found no link to this fault |
| Firewall | ✅ | The `aab` drops I reviewed are inbound telnet and outbound mDNS, none for the probe hosts [8] |
| Dynamic IP updates | ✅ | None in the `aab-1` or `aab-2` logs |
| Asymmetric routing | ❌ (effect of the filter) | After 14:29:05, `gre5` on `aab-1` still receives about 15 packets/s but sends under 2. With only the default route left, LAN replies would head out the ISP link [5][7] |
| Routing intent | ❌ | The tunnels are up, but the filter keeps their routes out of forwarding [4] |
| Path selection | — | No path-selection feature seen in this deployment's configs or metrics |
| Other time series and flows | ✅ | Sampled flows and counters show a test-like transfer to port 5201 and about 2 Mbps of traffic; no interface errors or drops on `aab-1` [7] |
| Other logs | ✅ | DHCP "no free leases", NTP and SSH messages look like background noise and don't explain the outage |

**Tool coverage:** I used inventory, configs, interfaces, ISP lines, metrics, logs, probes, flows, counters and vtysh. IP-owner lookup wasn't needed. There are no ticket-history, documentation or chart tools here.

**Sources**
- [1] `aab-1` and `aab-2` syslog (watchfrr and keepalived), `ha_state`, and gaps in `aab-1` counters
- [2] `aab-2` syslog, `daemon_up`, `show watchfrr`, `show ip ospf neighbor`
- [3] Probes: `host3` to others, `host3` to `host1` in 5 s buckets, `host1` to others
- [4] `aab-1` `show running-config` and central device config
- [5] `aab-1` `show ip route`, route summary, OSPF neighbours, `route_total{table=fib}`
- [6] `hq-2` `eth2` counters, `line_probe_up`, `tunnel_status`
- [7] `aab` tunnel and line-probe metrics, interface counters, flows
- [8] Syslog from `aab` and other sites (firewall, nurse, kernel)

I submitted the diagnosis as **ongoing**.
