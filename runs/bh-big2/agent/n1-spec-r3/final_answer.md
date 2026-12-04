<!-- cost_usd=0.8580650999999999 turns=38 duration_ms=54468 -->
## HQ cannot reach 172.16.3.10: blackhole route on hq-1 (still ongoing)

**Cause:** hq-1, the HQ VRRP master, has a stray kernel route, `172.16.3.0/25 unreachable (blackhole)`. It is more specific than the correct OSPF route (`172.16.3.0/24` via aab-1 on gre5), so hq-1 drops traffic to 172.16.3.0–127. That range includes the file server and the aab gateway LAN addresses.

**Since:** about 14:44:44 UTC. It was still present at 14:46:44.

**Evidence:**
- hq-1's kernel route count went from 1 to 2 between the 14:44:43 and 14:44:48 polls, which matches the route's age.
- Traffic received on hq-1 gre5 fell from 18 Mbps to almost nothing over the same window.
- The route is in neither the running nor the intended FRR config.
- Other sites still send traffic to the server. aaa-1 has a normal route to it, and aab-1's OSPF adjacency to hq-1 is Full.

**Actions:**
1. Confirm nobody added the route on purpose, for example to contain a security problem.
2. Remove it on hq-1: `ip route del blackhole 172.16.3.0/25`.
3. Check that the route is gone and that HQ users can reach the server.
4. Check shell and audit history and automation jobs around 14:44:40–14:44:50 to find what added it. I found no log entry for it, and I saw no alert.

Don't use a failover to hq-2 as a workaround without checking it first. As the standby it currently has no OSPF neighbours, which looks like normal standby behaviour, but I haven't tested a takeover.

**Separate issues, not the cause of this ticket:**
- Several WAN tunnel-down alerts are open. The lines on baf-2 and bai-2 appear to be flapping; I didn't investigate the others.
- The aab LAN's DHCP server is reporting no free leases.
- hq-1 logs show intermittent "conntrack table full" messages, which are worth a follow-up.

I submitted the diagnosis with confidence 0.97. I made no changes to any device.
