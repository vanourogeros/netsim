<!-- cost_usd=0.8793721999999999 turns=43 duration_ms=55943 -->
## Site aaa is still unreachable: tunnel MTU mismatch on aaa-1

**Status: ongoing.** In the latest probe bucket, pings from the other sites to host2 show 100% loss.

### Cause
- **Trigger:** after the power outage, aaa-1 restarted at 00:01:36 and took back VRRP master at 00:01:39.
- **Fault:** its tunnels `gre1`, `gre3`, `gre11` and `gre12` now have **MTU 1400**. The peers I checked (hq-1) and aaa-2 use **1476**, and aaa-1's logs show aab-1 advertising 1476 too.
- **Effect:** OSPF to hq-1 and aab-1 is stuck in database exchange (ExStart on aaa-1, Exchange on hq-1). aaa-1 learns no remote routes, and hq-1 has no route to `172.16.2.0/24`.
- **Why the gateway looks fine:** the WAN link and default route are up, and the tunnel monitors report the tunnels as up.

### What to do
1. On aaa-1, set the MTU on all four tunnels, e.g. `ip link set dev gre1 mtu 1476`.
2. Fix whatever sets 1400 at boot or in tunnel provisioning, or it may come back after the next reboot. I haven't identified that source.
3. Check that OSPF reaches Full, hq-1 learns `172.16.2.0/24`, and host1 can ping host2.
4. If the MTU can't be fixed right away, fail VRRP over to aaa-2, which has MTU 1476. It is currently backup with no OSPF neighbours, so confirm they form after the switch.

### Other problems found (separate tickets)
- **hq-2 ISP line `LINE-0021`:** it has been dropping for about 10–15 s roughly every minute since at least 23:36, taking most of hq-2's tunnels with it.
- **bai-1 `gre93` to baj-1:** it has the same 1400 vs 1476 mismatch, with OSPF stuck in ExStart since about 23:48.
- **bal to aaa:** probes from host16 to host2 lost packets between about 23:44 and 23:50, then recovered. I didn't investigate this.

I submitted the diagnosis with 0.95 confidence. I made no changes to any device.
