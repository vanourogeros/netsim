<!-- cost_usd=0.4327085 turns=41 duration_ms=70433 -->
## Site aab: still down at 09:27:30Z

aab-1 is VRRP master again, but it has no OSPF routes in its forwarding table, so the site can't reach other sites over the overlay. I've submitted the diagnosis; nothing on the routers was changed.

| # | Problem | Evidence | State |
|---|---|---|---|
| 1 | **aab-1 rebooted three times** (about 09:25:12, 09:25:52 and 09:26:32), which caused the failovers and your ticket | Uptime fell from about 40 days to 0, then reset twice more. aab-2 took over each time. | No further reboot so far (58 s uptime), too soon to call it stable. Cause unknown. |
| 2 | **aab-1 is blocking its own OSPF routes** (the current outage) | `ip protocol ospf route-map RM-OSPF-IN` points to a deny-only route-map. 21 OSPF routes are learned and 0 installed since about 09:26:56. LAN traffic dropped to almost nothing. | **Ongoing** |
| 3 | **ospfd on aab-2 is dead** since 09:26:05 | Restarts failed at 09:26:11 and 09:27:15. The next retry is due in under 2 minutes. | **Ongoing**, so there's no working backup |

## What to do, in order
1. **Remove the route-map from aab-1**, both the `ip protocol ospf route-map` line and `RM-OSPF-IN` if nothing else uses it. Then check that OSPF routes are installed and host3 can reach the other sites.
2. **Remove it from the central intended config too**, otherwise a push or reboot could bring it back. Find out who added it; I saw no log of the change.
3. **Fix ospfd on aab-2** and confirm it forms adjacencies when master. Don't force a failover to it before then.
4. **Investigate the aab-1 reboots** using console, power or hypervisor logs and any crash dumps. If they resume while aab-2 is broken, the site has no working gateway.
5. **Keep the ticket open** and tell the customer that connectivity to other sites is still down. aab-1 being master again doesn't mean service has recovered.

I put confidence at 0.87. The route filter and the dead ospfd are directly observed. The causes of the reboots and the ospfd crash aren't shown in the logs I checked.
