<!-- cost_usd=0.4536794 turns=35 duration_ms=51117 -->
**Site aab is still down.** It has had 100% probe loss to and from the other sites since about 14:05:30. The "aab-2 became master" alert is a symptom of three separate problems.

| # | Device | Problem | Evidence | Now |
|---|--------|---------|----------|-----|
| 1 | aab-1 (primary) | Rebooted abruptly three times, going down around 14:03:30, 14:04:10 and 14:04:50 | No shutdown logs, stale keepalived pid files at each boot, gaps in counters. aab-2 took over VRRP master each time. | Up and master since 14:05:09. No further reboot seen, but the cause is unknown. |
| 2 | aab-1 | `ip protocol ospf route-map RM-OSPF-IN`, with `deny 10`, keeps OSPF routes out of the forwarding table | Installed OSPF routes fell from 15 to 0 between 14:05:22 and 14:05:27. OSPF neighbours are still Full. | **This is causing the current outage.** |
| 3 | aab-2 (standby) | `ospfd` died at 14:04:35 and won't restart | "Failed to start ospfd" at 14:04:41 and 14:05:41. watchfrr is backing off for 120 s. | Still down, so the standby has no overlay routes. |

**What to do, in order**
1. **Restore service:** remove the `ip protocol ospf route-map RM-OSPF-IN` line and its deny route-map from aab-1. Then check that OSPF routes are installed and probes to and from host3 recover.
2. **Stop it coming back:** the same lines are in aab-1's central intended config, so remove them there too and find out who added them. The central configs also show `ip ospf passive` on tunnel interfaces, which aab-1's running config doesn't have. Check that before pushing any config.
3. **Don't fail over to aab-2 yet:** fix its `ospfd` first, starting with the stale pid 33 and any crash dumps.
4. **Find the reboot cause:** check power, console or hypervisor logs for aab-1. Consider a preempt delay so it doesn't grab master back as soon as it boots.
5. **Improve failover:** VRRP should track routing health, so a gateway without overlay routes can't hold master.

I made no changes, as my access is read-only. I submitted the diagnosis as **ongoing**, with confidence 0.87.
