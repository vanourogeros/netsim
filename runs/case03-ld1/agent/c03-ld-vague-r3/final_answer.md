<!-- cost_usd=1.2420983 turns=58 duration_ms=109026 -->
I've submitted the diagnosis and I'm writing up the summary now. **Site aab is still down.**

## Ticket summary: not resolved, although the customer thinks it's fine
The ticket was opened at 00:31:47, before the current outage started. It names no site, so I've listed every fault I found that matters. All times are UTC on 2026-12-04, with data up to 00:32:52.

### Urgent: site aab (172.16.3.0/24)
- **Down since about 00:32:20:** `aab-1` has `route-map RM-OSPF-IN deny 10` applied to OSPF. It has 123 OSPF routes in its routing table (RIB) but none in the forwarding table (FIB).
- **No failover:** `aab-1` still shows full OSPF adjacencies and remains VRRP master. Probes between host3 and other sites show 100% loss.
- **Earlier interruptions:** there were three, starting about 00:30:22, 00:31:02 and 00:31:42. `aab-1`'s services restarted each time, which looks like a reboot or power cycling, but no log gives the trigger.
- **Backup is broken:** `ospfd` on `aab-2` died at 00:31:27 and still won't start, so the third failover went to a gateway without working routing.

### Other faults

| Device | Problem | State |
|---|---|---|
| `aac-1` | Site outage from about 00:23:15 to 00:26:15: OSPF routes dropped out of the FIB, cause not logged | Recovered |
| `baj-1` | Tunnel to `bal-1` (gre102) has MTU 1400 instead of 1476; OSPF stuck in ExStart since 00:25:52 | Ongoing |
| `hq-2` | ISP line LINE-0021 drops for 10–15 s about once a minute | Ongoing |
| `aaa-2`, `bab-2` | Standby gateways: services restarted (`aaa-2`) and `ospfd` was down (`bab-2`) around 00:14–00:15 | Recovered |
| bag site, `bae-2` | Light probe loss at the bag site around 00:16–00:17; occasional ISP line probe losses on `bae-2` | bag recovered; `bae-2` intermittent |

## What to do now
1. **Remove the route filter on `aab-1`:** take out `ip protocol ospf route-map RM-OSPF-IN` and the route-map itself. The central intended config contains the same lines, so fix it there too or they may be pushed again. Then check the FIB and host3 probes.
2. **Repair `ospfd` on `aab-2`:** don't fail over to it before then.
3. **Investigate the `aab-1` restarts:** check power, hardware and console logs, and find out who added the route-map.
4. **Fix the remaining faults:** set gre102 on `baj-1` back to MTU 1476, and raise an ISP fault for LINE-0021.
5. **Follow up on `aac-1`:** check change and automation records for 00:23–00:26.
6. **Update the customer:** confirm which sites they meant, and tell them site aab is still down.

I put my confidence at 0.75. The current aab outage is directly visible on the router. The reboot explanation and the cause of the `aac-1` outage are less certain, and with no site in the ticket I can't tell which events the customer noticed. I changed nothing on the network.
