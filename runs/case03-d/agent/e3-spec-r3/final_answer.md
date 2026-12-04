<!-- cost_usd=0.7914268 turns=61 duration_ms=124431 -->
## Ticket: aab-2 took over as VRRP master (HA:VRRP:SEC:MASTER)

**Not resolved. Treat this as ongoing and high risk.**

### What happened
1. **aab-1, the primary, rebooted three times.** Uptime reset at about 09:25:12, 09:25:52 and 09:26:32, after roughly 40 days up. aab-2 took over each time, and aab-1 took mastership back a few seconds after each boot. The ticket matches the third takeover at 09:26:24. I saw no shutdown messages, so it looks like a crash, reset or power fault, but the telemetry doesn't show which.
2. **aab-2, the standby, can't properly take over.** Its `ospfd` died at 09:26:05, and restarts failed at 09:26:11 and 09:27:15. It was master without OSPF during the third takeover, so the site very likely lost its overlay connectivity then.
3. **aab-1 is filtering out all its OSPF routes.** `route-map RM-OSPF-IN deny 10` is applied to OSPF in both the running and central config. At 09:27:30 no OSPF route was installed, so traffic to other sites would follow the ISP default route and probably be lost.

### Current state (09:27:30)
aab-1 has been master since 09:26:39 and up for about 58 s. That is longer than the earlier ~40 s runs, but too short to call it stable. If it fails again, aab-2 has no OSPF to carry inter-site traffic.

### What's uncertain
- **Route filter timing:** aab-1 was still sending traffic into the hq-1 tunnel around 09:26:46–51, which doesn't fit the filter being active then. I found no log of when it was added.
- **Current impact:** traffic went idle after about 09:26:56, so I couldn't confirm that traffic is being lost now.

### Next steps
1. From host3 (172.16.3.10), test reachability to 172.16.1.10, 172.16.2.10 and 172.16.4.10.
2. If that fails, check with the change owner why the filter exists, then remove it from both the running and central config on aab-1.
3. Fix `ospfd` on aab-2, starting with its daemon and crash logs and disk space (`/var/log` is at 84%, though I haven't linked that to the failure).
4. Investigate aab-1's reboots through console, hypervisor or power logs and hardware health.
5. Don't force mastership to aab-2 until its OSPF works. After that, consider keeping it master until aab-1 proves stable.

I submitted the diagnosis with confidence 0.75. I made no changes to any device.
