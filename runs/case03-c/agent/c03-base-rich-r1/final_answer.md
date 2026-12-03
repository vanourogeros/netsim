<!-- cost_usd=0.4636484 turns=39 duration_ms=58674 -->
## Site aab is still down (as of 14:06:00 UTC)

Probes show 100% loss to and from host3 (172.16.3.0/24) since about 14:05:25. The `aab-2` takeover alert is a symptom of `aab-1` restarting.

| # | Device | Problem | Evidence |
|---|--------|---------|----------|
| 1 | `aab-1` (primary) | **Restarted three times** | FRR and keepalived started again at 14:03:45, 14:04:25 and 14:05:05, each after a telemetry gap. `aab-2` took over each time and handed back about 15 s later. |
| 2 | `aab-1` | **Deny-all route filter, causing the current outage** | `ip protocol ospf route-map RM-OSPF-IN` with `deny 10` is in place. OSPF has 21 routes but none are installed in the forwarding table, which dropped from 15 OSPF routes to 0 between 14:05:22 and 14:05:27. |
| 3 | `aab-2` (standby) | **`ospfd` is dead** | It went down at 14:04:35 and restart attempts at 14:04:41 and 14:05:41 failed. It has no OSPF routes. |

`aab-1` currently shows as VRRP master with two OSPF neighbours Full, so it looks healthy at a glance. Its traffic for other sites follows the default route out the ISP line instead of the tunnels.

## Actions, in order
1. **Remove the route-map on `aab-1`** from both the running config and the central intended config, so it doesn't get reapplied. Then check that OSPF routes are installed and host3 probes recover.
2. **Don't fail over to `aab-2` as a workaround.** It can't route to the other sites in its current state.
3. **Repair `ospfd` on `aab-2`** and collect any crash output. `watchfrr` was due to retry about 101 s after 14:06:00, with a 120 s backoff.
4. **Investigate the `aab-1` restarts** through power, console or hypervisor logs and change records. It has stayed up since 14:05:05, but that is too short to call it stable.
5. **Test failover** once both gateways are fixed.

## What I don't know
- **Cause of the restarts:** I saw nothing in the logs I checked that explains them. Calling them device reboots is my inference from the telemetry gaps, reset state and services all starting again.
- **Cause of the `ospfd` crash:** the logs show only that it exited and failed to restart.
- **Origin of the route-map:** I found no log entry showing who applied it. `aab-2` and `aaa-1` don't have it; I didn't check the other gateways' configs.
- **Log coverage:** the first network-wide log query was too large to read, so I relied on narrower queries, mostly on `aab-1` and `aab-2`.

I submitted the diagnosis as **ongoing**, with 0.88 confidence.
