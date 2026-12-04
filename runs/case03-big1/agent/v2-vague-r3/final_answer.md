<!-- cost_usd=1.32001 turns=65 duration_ms=136311 -->
**The problem is not over.** As of 10:59:38Z, site `aab` (172.16.3.0/24) is still faulty, even though the ticket says things look fine. The ticket names no site, so I picked `aab` from the telemetry; please confirm that with the customer.

| # | Fault | Evidence | Now |
|---|---|---|---|
| 1 | **`aab-1` (primary) rebooted three times**, booting at about 10:57:22, 10:58:02 and 10:58:42 | Uptime reset from about 40 days to zero, then twice more. Each time `aab-2` took over and `aab-1` took the role back about 16 s later. | Up for about 55 s, too short to call it stable. Cause unknown. |
| 2 | **`ospfd` is down on `aab-2` (standby)** since 10:58:13 | Restarts fail and it has no OSPF routes. The 10:58:31 takeover therefore had no routing to other sites. | Still down, so there is no working failover. |
| 3 | **`aab-1` blocks all its OSPF routes** with `route-map RM-OSPF-IN deny 10` | It has 267 OSPF routes and none are installed for forwarding. The line is in both the running and central config. | Active, so traffic to other sites should be failing. |

For fault 3, the filter itself is confirmed, but its start time is my inference. From about 10:59:03–10:59:11, sampled ping replies to the `aab` test host stop and LAN return traffic drops to about half. I did not run a direct connectivity test.

**What to do, in order**
1. Remove the route-map and its `ip protocol ospf` line on `aab-1`, and in the central config too. Find out who added it, then test from the `aab` LAN to HQ and other sites.
2. Collect crash data on `aab-2`, then restart `ospfd` and check that it forms neighbor sessions when it is master.
3. Investigate the `aab-1` reboots (power, hardware or hypervisor, crash dumps). Once `aab-2` is healthy, consider keeping `aab-1` from taking the master role back until it proves stable.
4. Ask the customer which site and what times they saw problems. I couldn't tie anything earlier today to a fault at `aab`.

**Also worth a look, not tied to this ticket:** routing and failover services restarted across essentially the whole network at about 10:56:20, and I don't know why. `aab-1` is also logging DHCP "no free leases".

I submitted the diagnosis with confidence 0.72.
