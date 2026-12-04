<!-- cost_usd=1.0601143 turns=52 duration_ms=106164 -->
I've just submitted the diagnosis, and I'm now writing up the short summary for you.

## Summary for the engineer on duty

The ticket names no site. I attributed it to **site aab** based on the telemetry, so please confirm that with the customer. **Traffic is working again via aab-1, but this shouldn't be closed.**

### What happened (UTC, times approximate)
| Reboot of aab-1 (primary) | aab-2 held the virtual IP | Note |
|---|---|---|
| 10:57:07–10:57:22 | 10:57:11–10:57:27 | |
| 10:57:47–10:58:02 | 10:57:51–10:58:07 | |
| 10:58:27–10:58:42 | 10:58:31–10:58:47 | aab-2 had no OSPF, so neither gateway had working overlay routing |

1. **aab-1 rebooted three times**, confirmed by uptime resetting to zero each time. I saw no orderly shutdown in the logs, so an unclean reset is likely. The cause (power, hardware, hypervisor or crash) is unknown.
2. **ospfd on the standby, aab-2, died at 10:58:13 and is still down.** Restarts failed at 10:58:18 and 10:59:23. The next retry was due about 105 s after 10:59:38. The logs don't show why it fails.

### Current state
- **aab-1:** up for only 55 s when I checked, compared with 39 s in each of the two previous up periods. It's too early to call it stable.
- **Redundancy:** there is none. If aab-1 drops again, expect the site to lose overlay connectivity.
- **Conflicting alerts:** tunnel-down and host-down alerts for aab-1 appeared at 10:59:21–26. The metrics I checked show no fourth outage, so they are probably delayed alerts, but recheck.

### What to do
1. **Fix ospfd on aab-2 first.** Collect FRR logs and any core dump, check memory, disk and config load, restart it, and confirm its OSPF config is back.
2. **Investigate the aab-1 reboots** using console or hypervisor logs, the previous boot's kernel log, and power and hardware checks. Ask the site about any power work.
3. **Don't fail over to aab-2 on purpose** until it's fixed. Keep watching aab-1's uptime.
4. **Afterwards**, consider a VRRP preempt delay so a rebooting aab-1 doesn't take the virtual IP straight back, then run a controlled failover test.
5. **Tell the customer** the issue is still open.

### Separate items to check
- **bag-2:** its tunnel to hq-1 showed 100% loss for 10–15 s about every 45 s. baj-2 also raised tunnel-down alerts, but I didn't check its metrics.
- **Other sites:** a burst of tunnel-down alerts around 10:58:21 wasn't investigated.
- **aab housekeeping:** logs show no free DHCP leases, a full connection-tracking table, high `/var/log` usage and NTP offset warnings. I found no established link to the reboots.

I submitted the diagnosis with confidence 0.85. I changed nothing on the network.
