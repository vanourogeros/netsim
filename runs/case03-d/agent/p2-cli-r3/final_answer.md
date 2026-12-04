<!-- cost_usd=0.3278684 turns=38 duration_ms=73903 -->
## aab: primary gateway restarting; site still without overlay routing

**Status at 09:27:30Z: still ongoing.** aab-1 holds VRRP master again, but it has no OSPF routes installed. aab-2 can't take over properly because its OSPF daemon (`ospfd`) is down.

### What happened
| Time (UTC) | Event |
|---|---|
| 09:25:04, 09:25:44, 09:26:24 | aab-2 takes over as master. The ticket matches the third takeover. |
| 09:25:12, 09:25:52, 09:26:32 | aab-1 uptime resets to 0. It takes mastership back about 8 s later each time. |
| 09:26:05 | `ospfd` on aab-2 dies. Restarts failed at 09:26:11 and 09:27:15. |
| 09:26:24–09:26:39 | aab-2 is master with no OSPF. |
| 09:26:51–09:26:56 | aab-1's installed OSPF routes drop from 15 to 0 and stay there. |

### What is wrong
1. **aab-1 keeps restarting.** This triggers the failovers. I saw no orderly shutdown in the logs, and the cause isn't visible in telemetry.
2. **aab-1 is master but filtering out its own OSPF routes.** `ip protocol ospf route-map RM-OSPF-IN` (deny) is active, so remote-site traffic would follow the ISP default route. Remote sites still send traffic for 172.16.3.0/24 towards aab-1. I found no log showing what re-applied the filter.
3. **The standby is broken.** aab-2's `ospfd` won't restart; the error is `pid 33 not running`.

### Actions, in order
1. **Restore routing on aab-1:** run `no ip protocol ospf route-map RM-OSPF-IN`, or re-run the HA master notify script (`/etc/ha/ha-notify.sh master`) after checking it. Then confirm OSPF routes are installed and host3 reaches the remote LANs.
2. **Recover `ospfd` on aab-2:** save any crash output first, then check for stale pid or socket files and restart it.
3. **Find why aab-1 restarts:** check console, hypervisor, power, kernel panic and watchdog records.
4. **Move mastership off aab-1 only once aab-2 is verified healthy.** Doing it now would move the site to a gateway with no OSPF.
5. **Keep the ticket open** and watch both gateways for at least 15–30 minutes. A fourth restart didn't show up when the roughly 40 s pattern suggested it would, but aab-1 has only been up 58 s.

I submitted the diagnosis with confidence 0.82. The restarts, the missing routes and the dead `ospfd` are directly observed. The underlying causes of all three are still unknown. I changed nothing on the routers.
