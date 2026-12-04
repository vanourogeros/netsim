<!-- cost_usd=1.0733977 turns=73 duration_ms=128295 -->
## Ticket result: site aab is still broken

The customer says it's fine now, but telemetry up to 10:59:38 UTC disagrees. The ticket names no site. I identified **aab** (LAN 172.16.3.0/24) from the alerts and metrics, so please confirm that with the customer.

### What happened (UTC)
| Time | Event |
|---|---|
| ~10:57:08–10:57:27 | aab-1 reboots, aab-2 takes over, aab-1 takes mastership back |
| ~10:57:48–10:58:07 | Same cycle again |
| 10:58:13 | OSPF daemon (`ospfd`) on aab-2 dies, and the restarts fail |
| ~10:58:28–10:58:47 | Third cycle; aab-2 is master with **no OSPF routing** |
| ~10:59:02–10:59:07 | aab-1 **drops all OSPF routes from its forwarding table** (219 → 0) |

### What's wrong now
- **aab-1:** `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf route-map RM-OSPF-IN`, blocks every OSPF route. Neighbours and VRRP still look healthy, so it doesn't fail over, and I saw no alert for it. Traffic to HQ and other sites can't use the overlay.
- **Central config:** the intended config for aab-1 contains the same lines. I found nothing showing who added or applied them.
- **aab-2:** `ospfd` is still down, so it can't take over.

### What to do, in order
1. **Remove the route filter on aab-1.** Check that about 219 OSPF routes are installed again and that the aab LAN can reach HQ (172.16.1.0/24).
2. **Remove it from the central config too**, so it isn't reapplied, and check the change history.
3. **Repair `ospfd` on aab-2.** Don't fail over to aab-2 before it works.
4. **Investigate the three aab-1 reboots** (console and boot logs, power, hardware, crash dumps), and consider a VRRP preempt delay.
5. **Tell the customer it isn't resolved**, and keep watching the site for several hours.

### Still unknown
- I found no cause for the reboots or for the `ospfd` failure.
- No further reboot appears after 10:58:42, but that's under a minute of data, so don't treat aab-1 as stable.
- I didn't establish why some tunnels to standby gateways such as bag-2 show as down.

I've submitted the diagnosis with confidence 0.85. I made no changes to any device.
