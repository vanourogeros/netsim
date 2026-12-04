<!-- cost_usd=1.0500370000000003 turns=62 duration_ms=103934 -->
## Ticket not resolved: don't close it as "fine now"

The ticket names no site. I inferred **site aab** (172.16.3.0/24) from the telemetry, so please confirm that with the customer. Confidence is about 0.8.

### What happened (times in UTC, today)
| Time | Event |
|---|---|
| 10:57:22, 10:58:02, 10:58:42 | The primary gateway, **aab-1, rebooted three times**. VRRP failed over to aab-2 each time, and aab-1 took the address back within seconds of restarting. |
| 10:58:13 | **ospfd died on the standby, aab-2.** Restarts failed at 10:58:18 and 10:59:23. |
| About 10:59:04 | Replies to aab LAN traffic dropped by about half. |

The ticket was opened at 10:58:33, before the third reboot and that traffic drop.

### Still wrong at 10:59:38
1. **aab-1 is not installing any OSPF routes.** `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf`, is in both the running and the central intended config. It shows 267 OSPF routes learned and 0 installed, even though its neighbors are Full. HQ and other remote sites should be unreachable over the overlay.
2. **There is no working standby.** aab-2 has ospfd down and no OSPF routes.
3. **The cause of the reboots is unknown.** I saw no shutdown or crash message, and it could happen again.

I also couldn't find when the route-map was added or by whom. Placing it at about 10:59:04 is my inference from the traffic drop.

### What to do, in order
1. Check the change history for the route-map. Unless it was deliberate, remove it from both aab-1 and the central config, then confirm the routes install and HQ is reachable from the aab LAN.
2. Fix ospfd on aab-2 and confirm it can take over. Don't force it to be master before then.
3. Investigate the aab-1 reboots through console or hypervisor logs, power and crash dumps. Add a VRRP preempt delay until it proves stable.
4. Add alerts for reboots, ospfd being down, and OSPF routes that aren't installed.
5. Tell the customer the problem isn't closed, and ask them to test access to HQ and other sites.

The fleet-wide warnings (full connection-tracking tables, DHCP pools out of leases, NTP offset, disk usage) didn't appear tied to this ticket. I have submitted the diagnosis, and I changed nothing on any device.
