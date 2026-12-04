<!-- cost_usd=0.7043218 turns=60 duration_ms=97965 -->
## `aab-2` took over because primary `aab-1` keeps restarting

**Not resolved.** `aab-1` has held VRRP master since 10:58:47, but at 10:59:38 it had been up only about 55 s.

### What happened
- **Restarts:** `aab-1` rebooted at about 10:57:22, 10:58:02 and 10:58:42, after roughly 40 days of uptime before the first.
- **Failovers:** `aab-2` took over at 10:57:11, 10:57:51 and 10:58:31 (this ticket), and handed back each time `aab-1` returned.
- **Next cycle:** the expected restart around 10:59:07–10:59:22 doesn't show in uptime, interface counters or VRRP logs. A "host down" alert stamped 10:59:26 conflicts with that, so don't treat the loop as over.
- **Cause of the restarts:** unknown. I found no reboot command, SSH login or kernel panic in the logs I searched, and memory, CPU and the ISP line looked normal. Check power, hardware, hypervisor and watchdog out of band.

### Two other serious problems
1. **`aab-2` can't route over the overlay.** `ospfd` died at 10:58:13, and restarts at 10:58:18 and 10:59:23 failed. It had no OSPF neighbours during the 10:58:31 takeover, and another failover now would leave the same gap.
2. **`aab-1` installs no OSPF routes.** `route-map RM-OSPF-IN deny 10` blocks all of them (0 of 267 in the forwarding table). It is in both the running and intended config. I don't know when it was added, and there were no flow records to measure the impact. It doesn't explain the restarts.

### Next steps
1. Escalate `aab-1` for console, BMC or hypervisor checks, and replacement if it's hardware.
2. Fix `ospfd` on `aab-2`. Don't move mastership to it until OSPF works there.
3. Ask the config owner about `RM-OSPF-IN` urgently. If it's unintended, remove it from both the central config and the router.
4. Watch `aab-1` for at least 15–30 minutes and test connectivity from the site LAN before closing.

Tunnels to `bag-2` and `baj-2` are also being reported down by many gateways. Neither device has rebooted, so look at that separately. I've submitted the diagnosis with confidence 0.8.
