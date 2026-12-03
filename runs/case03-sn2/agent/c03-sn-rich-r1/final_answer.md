<!-- cost_usd=0.5135367 turns=33 duration_ms=51486 -->
## Site aab: still down (as of 14:29:37 UTC)

host3 has had 100% probe loss to the other sites since about 14:29:05. The ticket's takeover alarm is real, but there are three faults behind the current picture.

| # | Device | Fault | Evidence | State |
|---|---|---|---|---|
| 1 | aab-1 (primary) | **Repeated abrupt restarts** | Back up at about 14:27:22, 14:28:02 and 14:28:42 after roughly 15–20 s gaps. Daemons cold-started each time, and the last two found stale keepalived PID files. aab-2 took over as master each time (14:28:30 is the latest), then aab-1 took it back. | No new restart seen since 14:28:42, but not proven stable |
| 2 | aab-1 | **OSPF routes blocked from the forwarding table** by `ip protocol ospf route-map RM-OSPF-IN` (`deny 10`) | OSPF routes installed fell from 117 to 0 at about 14:29:02–05 (123 still learned). Neighbours had come up Full after the last restart. The line is in both the running and central config. | **Active; the current outage** |
| 3 | aab-2 (secondary) | **`ospfd` is dead** | Died at 14:28:12. Restarts failed at 14:28:17 and 14:29:22 ("pid 33 not running", "Failed to start ospfd!"). | Active, so failing over to aab-2 won't restore service |

## Actions, in order
1. **Remove the route-map on aab-1** from both running and central config. Check that OSPF routes install and host3 probes recover. Find out who added it and whether other devices have it.
2. **Recover `ospfd` on aab-2.** Clear the stale PID state and restart FRR. Its running config currently shows no OSPF settings, so confirm they load and neighbours reach Full.
3. **Investigate the aab-1 restarts:** power, console and crash logs, and hardware. The telemetry doesn't show why it restarted.
4. **After aab-2 is healthy,** consider making it master, with preemption disabled on aab-1, until aab-1 is proven stable.
5. **Later:** make VRRP give up mastership when routing is broken, and clean up `/var/log` on the gateways (86–89% full).

I submitted the diagnosis as **ongoing**, with 0.9 confidence. I made no changes to any device. The central config also shows `ip ospf passive` on the tunnel interfaces, which the running config on aab-1 doesn't have even though its neighbours are up. I didn't treat it as a cause, but check it before pushing the central config back to either gateway.
