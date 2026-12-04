<!-- cost_usd=0.8041335000000002 turns=63 duration_ms=104410 -->
## Site aab: still down to other sites as of 09:27:30Z

Neither gateway currently has a working path over the overlay (the tunnels to other sites).

| Problem | Where | Since | State |
|---|---|---|---|
| OSPF routes blocked from the forwarding table | aab-1 (current VRRP master) | between 09:26:51 and 09:26:56 | **Ongoing; this is the current outage** |
| `ospfd` dead, restarts failing | aab-2 (standby) | 09:26:05 | **Ongoing**; next automatic retry around 09:29:15 |
| Three abrupt restarts | aab-1 | about 09:25:00 to 09:26:39 | Paused, not proven fixed |

**What raised the ticket:** aab-1 restarted three times, about 40 s apart. Each time aab-2 took over as VRRP master and aab-1 then took it back. The 09:26:24 takeover matches your alert. By then aab-2's `ospfd` had died, so the LAN had no route to other sites until aab-1 returned at 09:26:39.

**Why it's still down:** aab-1 has `route-map RM-OSPF-IN deny 10` applied to all OSPF routes. It still learns 21 routes but installs none, so traffic for other sites goes to the ISP default route. VRRP doesn't check routing, so aab-1 stays master. The same lines are in the central intended config, so fixing only the router may not last.

## What to do, in order
1. **Remove the route-map on aab-1**, both the `ip protocol ospf` line and the route-map itself. Check that the OSPF routes install (about 15) and that host3 can reach the other sites.
2. **Remove it from the central config too**, and find who added it. Don't push that file as it stands without also checking its `ip ospf passive` lines on the tunnels.
3. **Fix `ospfd` on aab-2.** Don't fail over to it until its neighbors with hq-1 and aaa-1 are back.
4. **Investigate the aab-1 restarts** (console, power, hypervisor, crash dumps). Once aab-2 is healthy, consider keeping it as master until aab-1 is proven stable.
5. **Later:** add a VRRP preempt delay and make VRRP track routing health.

## What I don't know
- **Restart cause:** aab-1 logged no shutdown, and the leftover process ID files suggest an unclean stop.
- **`ospfd` cause:** the log only shows `read returned EOF` followed by failed restarts.
- **Route-map origin:** I found no log of who applied it or when. The timing comes from the route counters.
- **Whether the restarts are over:** aab-1 had been up 58 s, only somewhat longer than the earlier 39 s runs.

I submitted the diagnosis with confidence 0.85. I made no changes to any device.
