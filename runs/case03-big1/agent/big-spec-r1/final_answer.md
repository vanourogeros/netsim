<!-- cost_usd=0.7894822999999999 turns=51 duration_ms=89656 -->
**The aab problem is still ongoing at 10:59:38Z.** aab-1 is master again, but about half of host3's traffic is getting nothing back, and the standby can't take over properly. I submitted the diagnosis with confidence 0.85.

| # | Finding | Evidence | State |
|---|---|---|---|
| 1 | **aab-1 rebooted three times, which triggered the ticket** | Uptime reset at 10:57:22, 10:58:02 and 10:58:42. aab-2 took over each time and handed back, as VRRP is configured to. The ticket matches the 10:58:31 takeover. | Cause unknown. Up only 55 s, so not proven stable. |
| 2 | **ospfd is dead on standby aab-2** | It died at 10:58:13 and restarts failed at 10:58:18 and 10:59:23. aab-2 has no OSPF neighbours or routes. During the ticket's takeover, host3 got almost no replies. | Ongoing. Next retry about 11:01:23. |
| 3 | **aab-1 installs none of its OSPF routes** | `route-map RM-OSPF-IN deny 10` is applied with `ip protocol ospf`, so 0 of 267 routes reach the forwarding table. It is in both the running and central config. | Ongoing. Return traffic to host3 roughly halved from about 10:59:07–11. |

The timing of finding 3 is my inference from traffic counters. I found no log showing when or by whom the route-map was added.

**What to do, in order**
1. **Fix the route filter on aab-1.** Remove it or add the intended permit, in the central config as well so it isn't pushed back. Then check that routes install and host3 traffic recovers.
2. **Restore OSPF on aab-2** while it is still standby. Find out why ospfd won't start, and confirm all 26 neighbours come back.
3. **Investigate the aab-1 reboots** through console or hypervisor logs, power, watchdog and crash dumps. Once aab-2 is healthy, consider making it preferred or disabling preemption.
4. **Keep the ticket open.** Watch aab-1 uptime and VRRP state for at least 15–30 minutes, and test reachability from host3 to remote sites.

I also saw DHCP pool exhaustion, high NTP offset, `/var/log` filling up and "conntrack table full" messages (the last on many devices). I haven't tied any of them to this ticket, but they are worth separate follow-up.
