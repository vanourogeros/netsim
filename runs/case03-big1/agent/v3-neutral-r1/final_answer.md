<!-- cost_usd=1.1855115999999999 turns=67 duration_ms=169356 -->
**Site aab is still broken as of 10:59:38 UTC.** The ticket names no site, so I've assumed aab is the one meant; please confirm that with the customer. I've submitted the diagnosis with confidence 0.65.

## What happened
| Time (UTC, approx.) | Event |
|---|---|
| 10:57:07–10:57:27 | Primary gateway aab-1 went dark and rebooted; aab-2 took over and carried traffic |
| 10:57:47–10:58:07 | aab-1 rebooted again; aab-2 carried traffic again |
| 10:58:13 | OSPF daemon on aab-2 died, and restarts have failed since |
| 10:58:27–10:58:47 | aab-1 rebooted a third time; aab-2 took over with no OSPF routes, so the failover didn't work |
| From about 10:59:05 | aab-1 is up, but about half of the traffic seen on the LAN test host goes unanswered |

## Current faults
- **aab-1 isn't using its OSPF routes.** A deny-all route filter (`RM-OSPF-IN`) leaves 0 of 267 routes in its forwarding table. OSPF neighbors and tunnels still look healthy. The filter is in both the running config and the central intended config.
- **aab-2 can't act as backup.** Its OSPF daemon is down.

## What to do, in order
1. **Remove the filter on aab-1**, in both the running and central config, after checking who added it and why. Then confirm routes install and traffic gets replies.
2. **Fix OSPF on aab-2** and collect the crash information.
3. **Investigate the aab-1 reboots** through console, power and hardware or hypervisor logs. The logs show no clean shutdown.
4. **Once aab-2 is healthy, consider making it primary** until aab-1 proves stable.
5. **Keep watching aab-1** for at least 30 minutes.

## Uncertainties
- **Reboot cause:** I couldn't determine it from the telemetry.
- **Filter timing:** I inferred the 10:59:05 onset from traffic counters and found no log of a config change. Traffic was normal after earlier reboots, which I can't explain if the filter was already configured then.
- **Conflicting alerts:** alerts at 10:59:21–26 say aab-1 and its tunnels are down, but the metrics I checked show it up. Check it live before acting.

## Separate issues
- **Line drops:** bag-2 and baj-2, both secondary gateways, lose their ISP line for about 10 seconds every 45–50 seconds. Raise this with the ISPs.
- **Other sites:** there are also alerts on unrelated sites, such as heh-2 and nim-1, which I didn't investigate.
