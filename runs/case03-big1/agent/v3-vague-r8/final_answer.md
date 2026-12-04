<!-- cost_usd=0.7671011999999999 turns=33 duration_ms=76112 -->
## Site aab: not safe to close

The ticket names no site. I inferred **aab** (LAN 172.16.3.0/24) from the alerts and telemetry, so please confirm that with the customer.

### What happened
- **Primary gateway aab-1 rebooted three times**, at about 10:57:22, 10:58:02 and 10:58:42. Before that it had been up for about 40 days. I found no log explaining why.
- **Each reboot forced two failovers**, to aab-2 and back again. The approximate disruption windows, not counting OSPF reconvergence, were:
  - 10:57:08–10:57:27
  - 10:57:48–10:58:07
  - 10:58:28–10:58:47
- **Standby aab-2 lost its routing daemon (ospfd) at 10:58:13.** It had no OSPF neighbours from 10:58:17, so during the third window the site had no overlay routing. Restarts at 10:58:18 and 10:59:23 both failed.

### Current state (10:59:38)
- **aab-1:** it has been master since 10:58:47 with all 26 OSPF neighbours up. That is under a minute of stability, so it doesn't show the problem is fixed. The "host down" and tunnel alerts at 10:59:21–26 appear to be delayed ones, as there's no matching new reboot.
- **aab-2:** ospfd is **still down**. If aab-1 fails again now, expect a full overlay outage at the site.

### What to do
1. **Now:** find out why ospfd exited and won't start on aab-2, then restore it. `/var/log` was 88% full, which is worth checking, though I haven't linked it to the failure.
2. **Find the cause of the aab-1 reboots:** check console or hypervisor logs, power, crash dumps and hardware.
3. **After aab-2 is healthy:** consider a VRRP preempt delay on aab-1, and test failover in a maintenance window.
4. **Keep the ticket open** and monitor both gateways.

### Separate items to check
- Tunnel-down alerts involving bag-2, baj-2, bak-2 and some HQ and aaa tunnels are still open. I didn't establish their cause.
- The aab gateways also log DHCP "no free leases" for the site LAN, so check the address pool.

I submitted the diagnosis with confidence 0.82. The reboots and the ospfd failure are clear in the data, but the root cause of both is still unknown.
