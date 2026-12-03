<!-- cost_usd=0.8591577 turns=56 duration_ms=84578 -->
## ⚡ TL;DR
Site aaa is **still unreachable**. It recovered from the power outage, but its main gateway `aaa-1` came back with the wrong tunnel packet size (MTU), so routing to the other sites never re-established.

## Root cause
After rebooting, **`aaa-1` gre1, gre3, gre11 and gre12 have MTU 1400**, while `hq-1`, `hq-2` and the standby `aaa-2` use 1476 [1][2].

- **Routing stuck:** OSPF cannot finish exchanging its database with `hq-1` (gre1) or `aab-1` (gre11). `aaa-1` has logged "MTU 1476 is larger than … 1400" since 14:23:32 UTC [3][4].
- **No routes either way:** `aaa-1` has no routes to other sites, and `hq-1` has none to 172.16.2.0/24 [5].
- **No failover:** `aaa-1` is alive and holds the master role. `aaa-2` stays standby, with OSPF passive by configuration [6].
- **Trigger:** the power outage. `aaa-1` adjacencies reached Full at 14:22:13 with no MTU warnings, and it restarted at 14:23:26 [3].

**Confidence: 96%** that the MTU mismatch is what blocks the site. Where the 1400 comes from is **not confirmed**. I suspect a boot-time interface setting that is wrong or wasn't saved; the intended routing config doesn't specify an MTU [7].

## 🚨 Impact assessment
- **Lost:** HQ and the other probed sites cannot reach hosts at site aaa. All 15 probing hosts show 100% loss to 172.16.2.10 in the latest partial minute (from 14:24:00) [8].
- **Onset:** loss from `host1` to `host2` began in the 14:23:00 bucket and has been 100% since 14:23:10 [8].
- **Not affected:** `host1` to the other 14 sites shows 0% loss from 14:23:40, with round trips of about 8–10 ms [8].
- **Status:** ongoing.

## 🎯 Recommended next steps
1. 🔴 On `aaa-1`, set MTU 1476 on all four tunnels (`ip link set dev <greX> mtu 1476` for gre1, gre3, gre11, gre12).
2. 🟠 Find where `aaa-1` gets 1400 at boot and persist 1476, so the next power cycle doesn't repeat this.
3. 🟠 Check `hq-2` eth2 (LINE-0021). It dropped twice, at about 14:22:57–14:23:07 and 14:24:07–14:24:17, with all three line probes failing [9]. It isn't causing this ticket, but it puts HQ redundancy at risk.
4. 🟢 Review VRRP tracking, since `aaa-1` stays master even with no working OSPF adjacency.

Don't use `ip ospf mtu-ignore` as a workaround; it only hides the mismatch.

**Resolve criterion:** `aaa-1` shows Full to 10.255.0.1 and 10.255.0.5, `hq-1` has a route to 172.16.2.0/24, and probes from 172.16.1.10 to 172.16.2.10 show 0% loss.

## Investigation detail

| Layer | Status | Evidence |
|---|---|---|
| Tunnel state | ⚠️ | `aaa-1` tunnel monitors are up with about 4 ms round trip, even though routing is broken. gre3 also lost traffic during the `hq-2` line drops [9] |
| Routing neighbors | ❌ | gre1 and gre11 are stuck before Full [4] |
| Live device state | ❌ | FRR daemons are up on `aaa-1`; MTU is 1400 and no remote routes are installed [1][5] |
| IPSec / VPN | ❓ | No IPSec status tool here (including `get_ipsec_status`). `charon` "Network is unreachable" messages appear on `aaa-1` and `hq-2` before the `aaa-1` restart [3] |
| ISP / WAN | ⚠️ | `aaa-1` LINE-0031 recovered after the reboot and its probes (198.18.255.1–.3) are green. `hq-2` LINE-0021 flapped [9] |
| HA cluster | ✅ | `aaa-1` master, `aaa-2` backup [6] |
| Host resources | ❓ | No CPU, memory or disk metrics. Logs show one "conntrack expectation table full" on `aaa-1` and `/var/log` at 86% on `hq-2` [3] |
| Firewall | ✅ | The drops seen in the `aaa-1`, `aaa-2` and `hq-2` logs don't involve HQ-to-aaa traffic [3] |
| Dynamic IP updates | ✅ | None seen in the logs I reviewed [3] |
| Asymmetric routing | — | Neither direction has a route over the overlay |
| Routing intent | ✅ | `aaa-1` running OSPF costs match intent. Tunnel passive mode is lifted on the master [7] |
| Path selection | — | No path-selection feature or data exposed here |
| Other metrics and flows | ✅ | A brief traffic burst from `host10` to `host2` before the outage looks unrelated [10] |
| Related or past tickets, documentation | — | No search tool available |

**Limits:**
- I attributed the empty neighbor table on `aab-2` to it being a standby, but didn't read its config.
- The `hq-1` log query returned only 100 of 281 lines.
- gre3 and gre12 need the MTU fix too, or they would likely fail the same way if `hq-2` or `aab-2` took over.

**Tool coverage:** I used ticket, inventory, config, interface, line, metric, counter, log, probe, flow and vtysh tools. I didn't need the IP-owner lookup. The diagnosis has been submitted.

**Sources**
1. `aaa-1` `show interface` and `show ip ospf interface`
2. `hq-1`, `hq-2` and `aaa-2` interface output
3. Device syslog
4. `show ip ospf neighbor` on `aaa-1`, `hq-1` and `aab-1`; `ospf_neighbor` metric
5. `show ip route` on `aaa-1` and `hq-1`
6. `ha_state` metric and `aaa-2` running config
7. `aaa-1` intended and running config
8. Ping probes
9. `hq-2` `line_probe_up`, eth2 counters and `tunnel_status`
10. `aaa-1` interface counters and sampled flows
