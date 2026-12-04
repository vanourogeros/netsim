<!-- cost_usd=0.9153427000000001 turns=72 duration_ms=146293 -->
**The ticket is not resolved, even though the customer says things seem fine.** The ticket names no site; the evidence points to **aab** (172.16.3.0/24).

## What happened (times UTC, approximate)

| Time | Event |
|---|---|
| 09:25:12, 09:25:52, 09:26:32 | aab-1 (primary) booted three times, with its uptime resetting each time. aab-2 took over and handed back each time. |
| 09:26:05 | ospfd on aab-2 (standby) died. Restarts at 09:26:11 and 09:27:15 failed. |
| 09:26:24–09:26:39 | The third failover landed on aab-2 with no overlay routing. |
| ~09:26:52 onwards | Traffic between aab and other sites stalled after aab-1 had come back. |

## Still broken at 09:27:30
1. **aab-1 is master but installs no OSPF routes.** `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf route-map`, rejects all of them (21 OSPF routes, 0 in the forwarding table). Traffic to other sites therefore goes out the default route to the ISP. The filter is in both the running config and the central intended config.
2. **aab has no working standby**, because ospfd on aab-2 is still down.
3. **The reboots may recur.** aab-1 has stayed up past the earlier 40-second cycle, but I don't know why it rebooted. The logs I read show no clean shutdown, which suggests a crash, power loss or forced reset.

## What to do, in order
1. Remove the route-map from aab-1 **and** from the central config. Then check that the routes install and that traffic to HQ, aaa and aac works.
2. Fix ospfd on aab-2. Its `/var/log` is at 84%, which is worth checking, though I haven't shown it's the cause. Don't reboot or fail over aab-1 until aab-2 is healthy.
3. Investigate the aab-1 reboots (power, console or hypervisor logs, crash dumps, manual resets).
4. Find out who added the route-map and why.
5. Tell the customer the problem is ongoing, confirm that aab is their site, and keep monitoring after the fixes.

## How sure I am
I submitted the diagnosis with confidence 0.82.
- **Directly observed:** the reboots, the dead ospfd and the missing routes.
- **Inferred:** when the filter took effect. I found no change log; the timing comes from traffic counters and sampled flows, since aab-1 was still forwarding into the HQ tunnel at 09:26:51.

The widespread NTP, IPsec and OSPF log messages on other gateways don't appear tied to this ticket, as far as I checked.
