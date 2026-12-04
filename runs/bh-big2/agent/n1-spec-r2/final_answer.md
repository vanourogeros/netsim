<!-- cost_usd=0.8156566999999999 turns=42 duration_ms=64177 -->
**The server is unreachable from HQ because of a rogue blackhole route on hq-1, and the problem was still ongoing at 14:46:44 UTC.**

**Cause**
- hq-1 (HQ primary, current VRRP master) has `172.16.3.0/25 unreachable (blackhole)` as a kernel route.
- It is more specific than the correct OSPF route `172.16.3.0/24` to aab-1 over gre5, so traffic to `172.16.3.10` is dropped at hq-1.
- It appeared around **14:44:44 UTC**, going by the route's age and the static route count on hq-1.
- It isn't in the running or intended FRR config, so it was added outside FRR. I found no log showing who or what added it.
- The hq-1 to aab-1 OSPF adjacency is Full, and other sites with direct tunnels to aab were still reaching the server.

**Impact is wider than the ticket**
- Everything hq-1 forwards to `172.16.3.0–127` is affected, not just the file server.
- Site aac (`172.16.4.0/24`) routes to aab through hq-1, so it is very likely affected too. I inferred this from routing; flow samples don't confirm it.

**What to do**
1. Check that the block wasn't deliberate, for example a security containment.
2. If it wasn't, remove it on hq-1: `ip route del blackhole 172.16.3.0/25`.
3. Confirm hq-1 uses the `/24` via gre5 again, then test from HQ and from site aac.
4. Check shell and automation history on hq-1 around 14:44:40–14:44:48 so the route isn't re-applied.
5. Don't fail over to hq-2 as an unplanned workaround. It is a standby with passive tunnels and no OSPF routes until it takes over.

**To follow up separately**
- There are open WAN tunnel-down alerts from about 14:45–14:46 on aab, aaa and several other sites. I didn't investigate their cause.
- hq-1 also logs "conntrack table full" drops (starting before this fault) and disk and NTP warnings.

I submitted the diagnosis with confidence 0.97. I made no changes to any device.
