<!-- cost_usd=0.4040303 turns=24 duration_ms=43275 -->
Diagnosis has been submitted and accepted; I'm now writing the short summary for the duty engineer.

**Status: ongoing.** Site aab (172.16.3.0/24) is cut off from the other sites, with host3 probes to host1, host2 and host4 at 100% loss. My confidence is 0.85.

| # | Device | Problem | Evidence |
|---|--------|---------|----------|
| 1 | aab-1 (primary) | Repeated restarts, which caused the "aab-2 became master" alert | Full stack cold starts at about 14:03:45, 14:04:25 and 14:05:05, about 20 s counter gaps, stale keepalived PID files. aab-2 took master after each outage, and aab-1 preempted back about 15 s later. |
| 2 | aab-1 | OSPF routes are blocked from the kernel forwarding table (current outage) | From about 14:05:27 OSPF has 21 routes in the RIB and 0 in the FIB, while aab-1 is still master. Its central config has `ip protocol ospf route-map RM-OSPF-IN` pointing to a `deny 10` entry; aab-2 has neither. |
| 3 | aab-2 (secondary) | `ospfd` is dead, so it can't serve as backup | It exited at 14:04:35, restarts failed at 14:04:41 and 14:05:41, and it was still down at the last poll. |

**What to do, in order**
1. On aab-1, remove the `ip protocol ospf route-map RM-OSPF-IN` line and the route-map from both the running and central config. Confirm OSPF routes return to the FIB and the probes recover.
2. On aab-2, get `ospfd` running and find out why it won't start (the restart script reports that pid 33 is not running). Don't force a failover to it before then.
3. Check aab-1's power, console and crash logs. If the restarts come back after aab-2 is healthy, make aab-2 the preferred master.
4. Check change history for who added the route-map, and make VRRP give up master when `ospfd` or routes are missing.

**Not established**
- **Why aab-1 restarted:** telemetry shows the restarts but not whether power, hardware or a crash caused them.
- **When the route filter was applied:** I found no log of it. The timing comes from the FIB metrics, and I did not see aab-1's running config, only the central copy.
- **Why `ospfd` on aab-2 exited:** the log only shows `read returned EOF`.
