<!-- cost_usd=0.33640289999999995 turns=24 duration_ms=46786 -->
Diagnosis is submitted and accepted; I'm now writing up the short summary for the on-duty engineer.

**Site aab is still down.** host3 has had 100% loss to host1, host2 and host4 since the 14:05:40 probe bucket.

| # | Device | Problem | Evidence |
|---|--------|---------|----------|
| 1 | aab-1 (primary) | Restarted three times, which triggered the VRRP alert | Boot sequences at 14:03:45, 14:04:25 and 14:05:05, stale keepalived pid files and polling gaps. aab-2 became master at 14:03:34, 14:04:14 and 14:04:54. |
| 2 | aab-1 | A deny-all route-map (`RM-OSPF-IN`) keeps OSPF routes out of the forwarding table | Kernel OSPF routes fell from 15 to 0 after about 14:05:22–27, while the routing table still held 21 and both neighbors stayed up. aab-1 is currently master. |
| 3 | aab-2 (secondary) | `ospfd` is dead | It died at 14:04:35, and restarts at 14:04:40 and 14:05:41 failed. |

**Actions, in order**
1. Remove `ip protocol ospf route-map RM-OSPF-IN` and the route-map from aab-1, both running and central config. Then confirm routes are back in the forwarding table and probes recover.
2. Repair and restart `ospfd` on aab-2. Until then, failover won't restore connectivity.
3. Find the cause of the aab-1 restarts (power, hardware or hypervisor). If they resume after aab-2 is fixed, consider disabling preemption or lowering aab-1's VRRP priority.
4. Check change history for who added the route-map and why.

**Limits of this diagnosis** (submitted confidence 0.9)
- The route-map change isn't logged, so I inferred when it took effect from the route counts.
- Telemetry doesn't show why aab-1 restarted. No further restart appears after 14:05:05, but that is too short a window to call it stable.
- aab-1's ISP line probes and tunnel monitors show up, so they don't point to a line fault.
