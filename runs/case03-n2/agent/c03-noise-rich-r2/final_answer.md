<!-- cost_usd=0.40940990000000005 turns=28 duration_ms=48582 -->
## Diagnosis: site aab is still down (submitted, confidence 0.9)

Site aab (172.16.3.0/24) can't reach the other sites. Probes to and from host3 showed 100% loss in the latest bucket (14:37:00).

| # | Device | Problem | Evidence |
|---|--------|---------|----------|
| 1 | `aab-1` (primary) | **Restarted three times**, likely the trigger for the ticket | It went silent at about 14:34:47–35:02, 14:35:26–42 and 14:36:06–22, then cold-started each time. `aab-2` took over as master each time, and `aab-1` took the role back after restarting. |
| 2 | `aab-1` | **A route-map is blocking all OSPF routes** (the main cause of the current outage) | `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf`, is in both the running and central config. Installed OSPF routes dropped from 15 to 0 around 14:36:40. Its neighbours still show Full, and it is currently master. |
| 3 | `aab-2` (standby) | **`ospfd` is dead** | It crashed at 14:35:52 and restarts failed at 14:35:57 and 14:37:02. It has no inter-site routes, so it couldn't carry that traffic when it took over at 14:36:11. |

## What to do, in order
1. **Remove the route-map on `aab-1`**, both the `ip protocol ospf route-map` line and the route-map itself. Fix the central config too so it isn't pushed back, and find out who added it. Then check that routes and probes recover.
2. **Don't fail over to `aab-2`** until its `ospfd` is fixed, as it can't currently reach the other sites.
3. **Repair `ospfd` on `aab-2`:** find out why it crashed and won't start, then restart it.
4. **Investigate the `aab-1` restarts:** check power, console, boot reason and crash logs. There has been none since the 14:36:22 recovery, but that is less than a minute of history, so keep watching.

## Not established
- **Why `aab-1` restarted:** the telemetry shows the silence and cold starts, but not whether it was power, hardware or software.
- **Who added the route-map, and why:** I saw no log entry for the change.
- **Why `aab-2`'s `ospfd` crashed:** the log only shows that its connection closed unexpectedly.
- **Other warnings:** I found no link between this outage and the `/var/log` disk usage or "conntrack expectation table full" messages.

I made no changes to any device.
