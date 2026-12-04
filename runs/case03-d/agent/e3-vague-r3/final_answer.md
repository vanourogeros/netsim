<!-- cost_usd=0.974839 turns=69 duration_ms=108892 -->
I've just submitted the diagnosis for site `aab`, and I'm writing up the summary for you now.

## The problem at `aab` is still ongoing

Although the customer says it seems fine, the `aab` LAN (172.16.3.0/24) had no working overlay path to the other sites as of 09:27:30Z. The ticket doesn't name a site; I picked `aab` from its logs and metrics.

| Time (UTC, 4 Dec) | What happened |
|---|---|
| ~09:25:12, 09:25:52, 09:26:32 | `aab-1` (primary) rebooted. `aab-2` took over each time and `aab-1` took back control after each boot, causing short gaps. |
| 09:26:05 | The routing process (`ospfd`) on `aab-2` died. Restarts failed at 09:26:11 and 09:27:15. |
| ~09:26:24–09:26:45 | `aab-2` was active with no OSPF routes, so inter-site traffic was down until `aab-1` reconverged. |
| ~09:26:52–56 onward | `aab-1` stopped installing any OSPF routes (15 down to 0 in the forwarding table), with no reboot. **Still the case.** |

**Current cause:** `aab-1` has `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf route-map RM-OSPF-IN`. It is in both the running and the central config. OSPF neighbors are still up, so the router can look healthy, but traffic to other sites follows the default route to the ISP.

## Actions, in order
1. **Remove the route-map on `aab-1`**, in both running and central config. Then check that the OSPF routes are installed and test traffic both ways between `aab` and the other sites.
2. **Find out who or what added it**; I found no log entry for the change.
3. **Repair `ospfd` on `aab-2`** and check disk space (`/var/log` is at 84%, though I haven't shown that's the cause). Until then there is no working standby.
4. **Investigate the `aab-1` reboots** using console, power and crash logs. I saw no shutdown messages, and the cause isn't known.
5. **Consider delaying failback**, so `aab-1` doesn't take over again before routing is ready.
6. **Tell the customer the issue is not resolved.**

I put my confidence at 0.85. The fleet-wide log warnings (NTP, disk, DHCP and so on) showed no link to this ticket. I changed nothing on any device.
