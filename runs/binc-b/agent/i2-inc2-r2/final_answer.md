<!-- cost_usd=0.2988184 turns=23 duration_ms=39775 -->
The server is unreachable because ce05.custb, the router at the server's site, now has a route that discards traffic for part of its own LAN. The problem is still happening.

**What's wrong:** ce05.custb has a blackhole route for `172.20.4.0/25`, which covers 172.20.4.10. When I checked at 11:24:51Z it was 1m20s old, so it was added at about 11:23:31Z. A /25 is more specific than the LAN's own /24, so ce05 drops that traffic instead of sending it out eth2 to the server.

**Evidence:**
- The network path is fine. ce04.custb, at the customer's other site, routes `172.20.4.0/24` to ce05 across the backbone. Both routers' BGP sessions are up, and so are IS-IS, LDP, the interfaces and ping.
- Traffic out of ce05 eth2 toward the server went from 1–30 Mbps to 0 at 11:23:39Z. Traffic arriving at ce05 from the backbone dropped at the same moment.
- Traffic is still coming in from the customer at ce04, so the other site keeps sending but nothing reaches the server.
- The route was added outside the router's routing software, either by hand or by a script on the box. I found no log entry or inventory change that explains it.
- Both custb routers restarted their routing software at 11:16Z, but that isn't the cause: traffic flowed normally again until 11:23:39Z.

**Recommended actions:**
1. Find out who or what added the route around 11:23:30Z: shell history, automation runs, cron jobs, change tickets. If it was put there on purpose (for example as attack mitigation), check with the customer before removing it.
2. Remove it on ce05.custb: `ip route del blackhole 172.20.4.0/25`.
3. Check that 172.20.4.10 again routes out eth2, that traffic on ce05 eth2 recovers, and that the customer can reach the server from their other site.
4. Consider alerting on unexpected blackhole routes on customer routers.

The other open alarms (BGP peers and access links down for other customers) have nothing to do with custb.
