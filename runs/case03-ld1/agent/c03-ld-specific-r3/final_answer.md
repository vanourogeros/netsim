<!-- cost_usd=0.7669787 turns=50 duration_ms=73981 -->
**Site aab (172.16.3.0/24) is still cut off:** sampled probes to and from other sites show 100% loss since about 00:32:20. I submitted the diagnosis as **ongoing**, with confidence 0.9. I changed nothing on the network.

## Causes
1. **`aab-1` restarting (what raised the ticket):** it went down at about 00:30:20, 00:31:00 and 00:31:40, coming back each time after roughly 17 s. `aab-2` took over as VRRP master each time, and `aab-1` preempted when it returned. I saw no shutdown messages, so power, hardware or a forced restart are possible, but telemetry doesn't show which.
2. **Deny-all route-map on `aab-1` (current outage):** `ip protocol ospf route-map RM-OSPF-IN` with `deny 10` is in the running config. OSPF routes in the forwarding table dropped from 117 to 0 between 00:32:17 and 00:32:22. The OSPF neighbors are still Full, but `aab-1` is master and can't forward to other sites.
3. **`ospfd` down on `aab-2`:** it died at 00:31:27 and the automatic restart failed. The standby has no OSPF routes, so failing over to it won't restore service.

## Actions, in order
1. **Restore forwarding:** remove the `ip protocol ospf route-map` line and `RM-OSPF-IN` from `aab-1`. Check that the routes return and probes to `host3` recover.
2. **Fix the central config:** it contains the same route-map, so a re-push would bring the outage back. Find out who added it. The central copy also marks the tunnel interfaces `ip ospf passive`, which `aab-1` isn't running, so review it before pushing anything.
3. **Repair the standby:** restart `ospfd` on `aab-2` and confirm its neighbors and routes.
4. **Investigate the restarts:** check power, hardware and console logs on `aab-1`. Once `aab-2` is healthy, consider making it the preferred master until `aab-1` proves stable.

## Separate issue on `aac-1`
Open another ticket for this; I didn't establish a cause:
- `host4` had heavy to total loss from about 00:23 to 00:26, then recovered.
- Line probes on `LINE-0072` are failing.
- The `gre10` tunnel to `hq-2` is flapping repeatedly.
- The `gre15` and `gre16` tunnels show down.

Two interface-counter queries returned too much data to display, and I didn't read those saved files. I used narrower `eth1` queries instead.
