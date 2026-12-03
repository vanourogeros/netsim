<!-- cost_usd=0.7037842999999999 turns=48 duration_ms=105740 -->
## ⚡ TL;DR
**Site aab is still cut off from the other sites.** aab-1 kept restarting, which caused the failovers. It's master again but is no longer installing any OSPF routes, and the standby aab-2 has a dead routing daemon. The diagnosis is submitted as ongoing.

## Root cause
1. **aab-1 restarted uncleanly three times, which triggered the failovers.** FRR, keepalived and softflowd came back at 14:27:22, 14:28:02 and 14:28:42, with stale pid files and gaps in interface telemetry [1][2]. aab-2 took over at 14:27:10, 14:27:50 and 14:28:30 (the ticket event), and aab-1 preempted back each time [3].
2. **The current outage is an OSPF deny route-map on aab-1.** The running config has `route-map RM-OSPF-IN deny 10` applied through `ip protocol ospf route-map RM-OSPF-IN` [4]. OSPF routes in the forwarding table fell from 117 to 0 between 14:29:00 and 14:29:05, while 123 stayed in the routing table [5]. The same lines are in the central config. I found no log of the change or who made it.
3. **The standby is broken.** ospfd on aab-2 died at 14:28:12, restarts failed at 14:28:17 and 14:29:22, and it is still down [6].

**Confidence: 90%.** The route-map and the dead ospfd are confirmed on the devices. Why aab-1 restarted is unknown. Its process IDs keep rising and there are no kernel boot messages, so it could be a restart of the whole service stack rather than a power cycle, even though I filed it under reboot/power.

## 🚨 Impact
- **Now:** site aab can't reach other sites. Probes from host3, and from the other sites to host3, show 100% loss from about 14:29:10 [7].
- **Earlier:** there was intermittent loss during each aab-1 restart. From 14:28:30 to about 14:28:50 loss was total, with aab-2 master without OSPF routes and then aab-1 just taking back over [7].
- **Not affected:** host2 reached every other probed site except host3 with no loss [8].

## 🎯 Next steps
1. 🔴 **aab-1:** remove both route-map lines from the running and central config. Confirm OSPF routes are installed and host3 probes recover.
2. 🔴 **aab-2:** don't force a failover to it yet. Clear the stale ospfd pid state, start ospfd, and check that its OSPF config loads. Its running config currently shows no OSPF settings.
3. 🟠 **aab-1:** check power, hypervisor and crash records for the three restarts. Once aab-2 is healthy, consider keeping aab-1 as backup or turning off preemption until it's proven stable.
4. 🟡 **hq-2:** check eth2 (LINE-0021), which dropped twice [9]. Review its persistently down tunnels t16, t36, t44, t107 and t109 separately.
5. 🟢 **aab-1 and aab-2:** free space in `/var/log` (86–89%).

**Resolve criterion:** aab-1 has OSPF routes in its forwarding table, host3 probes are at 0% loss both ways, ospfd on aab-2 is up, and aab-1 has no new restarts. A VRRP role change alone doesn't resolve this.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ now / ❌ earlier | All four aab-1 tunnels are up since 14:28:45. Earlier drops on t7 and t8 to hq-2 line up with hq-2's line drops. hq-2's own view of t7 also shows an aab-1-only drop around 14:27:50–14:28:00 [9][10] |
| Routing neighbors | ❌ | aab-1 has Full adjacencies to hq-1 and aaa-1. aab-2 has none because ospfd isn't running [6][11] |
| Live device state | ❌ | aab-1 daemons are up but no OSPF routes are installed. aab-2 has only kernel, connected and local routes [5][6] |
| IPSec/VPN | ❓ | No IPSec status tool is available here. I saw single `charon` "Network is unreachable" messages in the logs [1][6] |
| ISP/WAN | ✅ aab / ❌ hq-2 | All three probe targets (198.18.255.1–.3) stayed up on LINE-0051 and LINE-0061. On LINE-0021 they failed twice [9][12] |
| HA state | ❌ | Repeated role changes. aab-1 is master and aab-2 is backup now [3] |
| Host resources | ❓ | There are no CPU or memory metrics. Logs show `/var/log` warnings and one "conntrack expectation table full" on aab-2 at 14:28:58; I found no link to the fault [1][6] |
| Firewall | ✅ | The drops I saw in aab logs are port 23 probes from outside and mDNS (port 5353), not inter-site traffic [1][6] |
| Dynamic IP updates | ✅ | None seen in the aab logs |
| Asymmetric routing | — | The outage is explained by missing routes on aab-1 |
| Routing intent | ❌ | The route-map blocks route installation despite healthy links [4] |
| Path selection | — | No path-selection feature showed up in the config or metrics |
| Other metrics and logs | ✅ | Flow records show host3 still sending into aab-1. A log search for "route-map" found nothing [13] |

**Tool coverage:** I used inventory, config, logs, metrics, counters, flows, probes and read-only vtysh. Related-ticket search, documentation search and charting tools aren't available in this environment.

**Sources**
1. aab-1 syslog
2. aab-1 interface counters (eth1, eth2)
3. `ha_state` metrics and VRRP logs on both aab nodes
4. aab-1 `show running-config` and central config
5. aab-1 `route_total`, `show ip route summary` and `show ip route`
6. aab-2 syslog, `daemon_up`, `show watchfrr` and route table
7. Probes from and to host3
8. Probes from host2
9. hq-2 `line_probe_up`, eth2 counters and `tunnel_status`
10. `tunnel_status` on aab-1 and aab-2
11. aab-1 `show ip ospf neighbor`
12. `line_probe_up` on aab-1 and aab-2
13. aab-1 flow records and log search
