<!-- cost_usd=1.0303056000000002 turns=47 duration_ms=86658 -->
I've submitted the diagnosis and I'm now writing up the summary for you.

## Site aaa is cut off from the other sites (still ongoing at 00:02:36Z)

**What happened**
- Probes from host2 (site aaa, 172.16.2.0/24) to host1 started losing packets at about 00:01:10Z, with 100% loss from 00:01:20Z. The last 3-minute window shows loss from host2 to all 15 other sites.
- Both gateways went quiet and cold-started: `aaa-1` at 00:01:36Z and `aaa-2` at 00:01:46Z. This points to a site-wide event such as power, but telemetry doesn't show the trigger.
- `aaa-1` is VRRP master again, but its tunnels (gre1, gre3, gre11, gre12) have MTU 1400 while `aaa-2`'s tunnels and the MTU advertised by `hq-1` and `aab-1` are 1476.
- OSPF to `hq-1` and `aab-1` is stuck in ExStart/Exchange, so `aaa-1` has no routes learned from other sites. Its ISP line probes are up.

**Next steps**
1. Set MTU 1476 on those four `aaa-1` tunnels, then check that OSPF reaches Full and host2 probes recover.
2. Find where the 1400 comes from (boot or provisioning scripts), or it may return at the next restart. I couldn't see when it was introduced.
3. If the fix is delayed, consider a controlled failover to `aaa-2`.
4. Check power and console logs at site aaa.

**Other problems found (not included as causes)**
- **`bai-1` to `baj-1`:** the same MTU mismatch (1400 vs 1476 on gre93) has kept this adjacency down since 23:48:07Z. I saw no probe loss when it started, but it needs fixing.
- **`bah-2`:** `ospfd` crashed at 23:57:06Z, failed two restarts and came back around 23:58:41Z. It's the backup gateway.
- **`bai-1` loss:** there was brief, low-level loss around 23:59–00:00Z, and its t46 tunnel to `hq-2` flaps.
- **Other tunnels:** several others, including some on `bah-2`, show down or slow. I didn't check their history.

**Confidence: 0.85.** The ticket says "since a while", but the aaa outage began only about 70 seconds before it was opened. Please ask the customer which users and applications are affected and since when. If they aren't at site aaa or relying on it, reopen the investigation.
