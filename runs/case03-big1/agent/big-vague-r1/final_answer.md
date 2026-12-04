<!-- cost_usd=1.171044 turns=68 duration_ms=122320 -->
**The problem is not over.** The customer reported it as fine, but at 10:59:38 UTC site **aab** had no OSPF routes in the primary gateway's forwarding table, and its standby couldn't take over. The ticket names no site; I picked aab based on the telemetry, so please confirm that's this customer.

| Time (UTC, approx.) | What happened |
|---|---|
| 10:57:08–10:57:28 | `aab-1` went silent and rebooted (first time in about 40 days); `aab-2` took over, then `aab-1` took back |
| 10:57:48–10:58:08 | Second reboot of `aab-1`, same failover and failback |
| 10:58:13 | `ospfd` on `aab-2` died; both restart attempts since have failed |
| 10:58:28–10:58:48 | Third reboot; `aab-2` took over without OSPF, so LAN traffic got almost nothing back |
| About 10:59:05 onwards | `aab-1` OSPF routes in the forwarding table fell from 219 to 0, and stayed there |

**Current fault:** `aab-1` has `route-map RM-OSPF-IN deny 10` applied through `ip protocol ospf route-map RM-OSPF-IN`, which blocks every OSPF route from being installed. It is in both the running config and the central config. Neighbours still show Full, so a neighbour check alone would look healthy.

**What to do, in order:**
1. **Remove the route-map now**, from both the central config and `aab-1`. Then check that the routes return and that `hq` is reachable from the aab LAN.
2. **Find out who added it.** I found no log entry for the change.
3. **Fix `ospfd` on `aab-2`,** and don't rely on failover until it's up and tested.
4. **Investigate the `aab-1` reboots** (console or hypervisor logs, power, watchdog, crash dumps). The cause isn't visible in the telemetry I checked.
5. **Keep watching and tell the customer it isn't resolved.** There was no fourth reboot by 10:59:38, but `aab-1` had been up for under a minute, so it could recur.

I submitted the diagnosis with confidence 0.85. User impact is inferred from routing state and interface counters, as no flow records came back for the aab LAN.
