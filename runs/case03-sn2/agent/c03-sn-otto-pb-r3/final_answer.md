<!-- cost_usd=0.5778386999999999 turns=48 duration_ms=87306 -->
## ⚡ TL;DR
Site **aab is still cut off** from the other sites. aab-1, the current master, has a routing filter that keeps all OSPF routes out of its forwarding table, and the standby aab-2 can't take over because its OSPF daemon is dead. The ticket itself came from aab-1 repeatedly restarting.

## Root cause
Three faults stack up (all times UTC, 2026-12-03):

1. **aab-1 restarted abruptly three times (this raised the ticket).**
   - It was back at 14:27:22, 14:28:02 and 14:28:42 [1].
   - Telemetry has gaps before each return, stale pid files were removed on the second and third logged starts shown above (and at 14:27:22), and no shutdown messages were logged [1][2].
   - aab-2 took over as master at 14:27:10, 14:27:50 and 14:28:30 [3].
   - **What triggers the restarts is unknown.**
2. **ospfd on aab-2 died at 14:28:12 and is still down.**
   - Restarts failed at 14:28:17 and 14:29:22 [3][4].
   - When aab-2 became master at 14:28:30, the site lost connectivity until aab-1 returned [5].
3. **An OSPF deny filter on aab-1 is causing the current outage.**
   - `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf route-map`, is in both the running and central config [6].
   - OSPF routes in the forwarding table fell from 117 to 0 between 14:29:00 and 14:29:05. 123 remain in the routing table and neighbors stay Full [7].
   - This began after the ticket opened (14:28:32), so it didn't cause the original failover.

**Confidence: 90%.** The filter and the dead daemon are confirmed directly on the devices. The restarts are clear, but their cause isn't, and I found no log of who added the filter or why ospfd died.

## 🚨 Impact assessment
- **Now:** users at aab (172.16.3.0/24) can't reach other sites. Probes between host3 and the rest are 100% lost [5].
- **Earlier:** there was intermittent loss during the restarts, and a total cut from about 14:28:30 to 14:28:46 [5].
- **Other sites:** probes from host1 to the 14 sites other than aab showed 0% loss after 14:29:05 [8].
- **Redundancy:** there is currently no working standby.

## 🎯 Recommended next steps
1. 🔴 On **aab-1**, remove `ip protocol ospf route-map RM-OSPF-IN` and the route-map from both running and central config. Check that `show ip route summary` shows about 117 OSPF routes in the forwarding table.
2. 🔴 **Don't force a failover to aab-2** until its ospfd is running.
3. 🟠 On **aab-2**, start ospfd and find out why it fails to start. Confirm with `show watchfrr`.
4. 🟠 Check power, console or hypervisor events and crash dumps for **aab-1** around 14:27:07, 14:27:47 and 14:28:27. If it restarts again once aab-2 is healthy, move mastership to aab-2.
5. 🟡 Trace who added the filter to aab-1.
6. 🟢 Make VRRP give up mastership when ospfd or OSPF routes are missing. Also check `/var/log` usage (aab-1 89%, aab-2 87%) and aab-1's DHCP "no free leases" message.

**Resolve criterion:** OSPF routes are installed on aab-1, ospfd is up on aab-2, and host3 probes succeed in both directions. Closing the ticket also needs a cause for the aab-1 restarts, or an explicit open follow-up for it.

**Escalation:** the fault is live and needs someone with write access now. The tools named no specific team or vendor contact.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ✅ | aab tunnels are up apart from brief down samples to hq-2 (t7, t8) around the restarts [9] |
| Routing neighbors | ❌ | aab-1 has Full adjacencies to hq-1 and aaa-1; aab-2 can't answer because ospfd is down [4] |
| Live device state | ❌ | aab-1 installs no OSPF routes; aab-2 has none in its table [4][7] |
| IPSec / VPN | ❓ | No IPSec status tool is available here. Logs show a `charon` "Network is unreachable" socket error on each node [1][3] |
| ISP / WAN | ✅ | All three probe targets (198.18.255.1–.3) stayed up on aab-1 eth2 (LINE-0051) and aab-2 eth2 (LINE-0061) in the collected samples. aab-1 eth2 shows no errors or drops [10] |
| HA cluster | ❌ | Repeated master changes; aab-1 has been master since 14:28:46 [1][3] |
| Host resources | ❓ | No CPU or memory metrics exist. Logs show only the `/var/log` warnings and one "expectation table full" kernel message on aab-2 [1][3] |
| Firewall | ✅ | The drops seen in the aab logs are inbound port 23 and UDP 5353 from other LAN addresses, not host3 [1][3] |
| Dynamic IP updates | ✅ | None seen in the aab logs reviewed [1][3] |
| Asymmetric routing | — | The loss is explained by missing routes |
| Routing intent | ❌ | The deny filter is in aab-1's central config and not in aab-2's [6] |
| Path selection | — | None seen in the aab configs |
| Other metrics and flows | ✅ | Sampled aab-1 flows show host3 traffic still arriving on the LAN side [11] |
| Other logs | ❓ | A "config" search on aab-1 from 14:28:50 returned nothing, so the filter change isn't logged there [12] |

**Sources:**
1. aab-1 logs
2. aab-1 interface counters and route metrics
3. aab-2 logs, `ha_state` and `daemon_up`
4. `show watchfrr`, `show ip ospf neighbor` and `show ip route`
5. Probes between host1 and host3
6. `get_device_config` and `show running-config`
7. `route_total` and `show ip route summary` on aab-1
8. Probes from host1
9. `tunnel_status`
10. `line_probe_up` and eth2 counters
11. aab-1 flows
12. aab-1 log search

**Tool coverage:** I used inventory, config, interfaces, ISP lines, metrics, logs, flows, probes and vtysh. No related-ticket, documentation or chart tools were available. Telemetry starts around 14:26:31, so nothing earlier could be checked.

I submitted the diagnosis with status **ongoing**.
