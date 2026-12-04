<!-- cost_usd=0.5268305 turns=39 duration_ms=59240 -->
## Site aab: the problem is still ongoing

The customer thinks things are fine again, but at the last sample (about 14:29:37 UTC) site aab (172.16.3.0/24) was still cut off from the other sites. Probes from host3 to host1 and host2 had been at 100% loss since about 14:29:05.

| Time (UTC) | Event |
|---|---|
| ~14:27:07–14:27:22 | `aab-1` (primary) restarts and `aab-2` takes over |
| ~14:27:47–14:28:02 | `aab-1` restarts again |
| 14:28:12 | `ospfd` on `aab-2` dies, and restarts fail at 14:28:17 and 14:29:22 |
| ~14:28:27–14:28:46 | `aab-1` restarts a third time; `aab-2` takes over with no OSPF routes, so the site is fully down |
| ~14:29:05 to now | `aab-1` stops installing any OSPF routes into its forwarding table |

## Causes
1. **Current outage, bad configuration on `aab-1`:** `route-map RM-OSPF-IN deny 10` is applied with `ip protocol ospf route-map RM-OSPF-IN`. `aab-1` holds 123 OSPF routes and forwards on none of them. Its neighbours stay Full and it stays VRRP master, so nothing fails over. The same lines are in the **central intended config**.
2. **No working standby:** `ospfd` on `aab-2` is still down.
3. **Earlier interruptions:** `aab-1` restarted three times with no clean shutdown logged. I can't tell from the telemetry whether it was power, hardware or a crash.

## What to do now
1. **Remove the route-map** and its `ip protocol` line from `aab-1` and from the central config. Then check that OSPF routes are back in the forwarding table and host3 probes recover.
2. **Don't force a failover to `aab-2`**, because it has no routes to the other sites.
3. **Fix `ospfd` on `aab-2`** and find out why it won't start.
4. **Investigate the `aab-1` restarts** (power, hardware, console logs). Also find out who made the route-map change.
5. **Tell the customer it isn't resolved.**
6. **Lower priority:** `/var/log` is 86–89% full on the aab gateways, and `aab-1` logged a DHCP "no free leases" message.

## Limits of this check
The telemetry I saw starts at about 14:26:30, so I can't speak to interruptions earlier today. The full all-severity log dump was too large to read, so I relied on warning-and-above logs for all devices and detailed logs for `aab-1` and `aab-2`. The low average loss between other sites appears to come from the start of that window; I confirmed this only for host2→host1 and host12→host1.

I submitted the diagnosis as **ongoing**, with confidence 0.92.
