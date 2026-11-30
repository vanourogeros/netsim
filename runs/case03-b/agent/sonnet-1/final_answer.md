<!-- cost_usd=0.6073715000000001 turns=36 duration_ms=79079 -->
**Status: ongoing.** As of 14:02:11 UTC, probes show 100% loss both to and from host3 at site aab (172.16.3.0/24) since about 14:01:40.

| Time (UTC) | Event |
|---|---|
| ~13:59:40, ~14:00:20, ~14:01:00 | aab-1 goes silent, then cold-starts about 16 s later each time. aab-2 takes VRRP master during each outage, which is what the ticket reports. |
| 14:00:46 | ospfd on aab-2 dies and stays down. |
| 14:01:04–14:01:19 | aab-2 is master with no OSPF, so the site is cut off from the other sites. |
| 14:01:32–14:01:37 | OSPF routes in aab-1's forwarding table drop from 15 to 0. This is the current outage. |

**Causes**
1. **aab-1 restarts:** there are telemetry gaps, stale PID files and no clean shutdown messages. I can't tell whether this was power, a crash or a forced reboot. None has been seen since 14:01:16.
2. **aab-2 ospfd failure:** watchfrr still shows it as `Up/Ignoring Timeout` and hasn't restarted it, so the standby can't carry inter-site traffic.
3. **aab-1 route filter:** the running config has `route-map FIB-FILTER deny 10` applied to OSPF, which isn't in the intended config. OSPF neighbours to hq-1 and aaa-1 are Full, but the learned routes aren't installed. I classed this as a forwarding-table programming fault; its origin is unknown.

**Actions, in order**
1. On aab-1, remove `ip protocol ospf route-map FIB-FILTER` and the route-map. Confirm routes show `O>*` and host3 probes recover.
2. Don't fail over to aab-2 as a workaround while its ospfd is down.
3. Restart ospfd on aab-2, collect crash evidence, and verify it forms adjacencies when master, using a controlled failover once aab-1 is fixed.
4. Check aab-1's console, power, hypervisor and crash logs, and watch for another restart.
5. Audit who or what added the route-map, and make sure it isn't saved in the startup config.

The second line on aac-1 (LINE-0072) shows probes down, but it is listed as provisioned and not in use, so I treated it as unrelated. I submitted the diagnosis with confidence 0.87 and changed nothing on any device.
