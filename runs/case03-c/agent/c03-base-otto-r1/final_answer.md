<!-- cost_usd=0.4732083 turns=40 duration_ms=63207 -->
## Ticket result: site aab is still down

I submitted the diagnosis (confidence 0.85). Since about 14:05:40, probes between host3 and the other three sites show **100% loss**, and it was still failing at 14:06:00.

### Causes
1. **aab-1 (primary) keeps restarting, which triggered the failovers.**
   - It came back from unclean restarts at about 14:03:45, 14:04:25 and 14:05:05, each after roughly 15 s of silence.
   - aab-2 took over as master each time. The 14:04:54 takeover matches your ticket.
   - The telemetry doesn't show whether it's power, hardware or a crash. ISP line probes on aab-1 were up in the samples I checked.
2. **aab-2 (backup) can't route.**
   - `ospfd` died at 14:04:35, and restarts failed at 14:04:40 and 14:05:41.
   - It was still down at 14:06:00, with no OSPF routes.
3. **aab-1 (master again) isn't forwarding over the overlay.**
   - It has `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf route-map RM-OSPF-IN`.
   - OSPF neighbors are Full and there are 21 OSPF routes in the routing table, but **none in the forwarding table** since about 14:05:27.
   - The route-map is also in the central intended config, so a reboot or config re-push could bring it back.

### What to do, in order
1. Remove the route-map and the `ip protocol ospf` line from aab-1, in both the running and central configs. Check that routes are installed and probes recover.
2. Fix `ospfd` on aab-2 and confirm its OSPF config loads. Until then it isn't a usable backup.
3. Investigate the aab-1 restarts through console and crash logs, power and hardware. Once aab-2 is healthy, consider keeping it as master if aab-1 is still unstable.
4. Check change history to find where the route-map came from.

I didn't see a fourth restart when the 40-second pattern predicted one (about 14:05:30), but it's too soon to say the restarts have stopped. I made no changes to any device.
