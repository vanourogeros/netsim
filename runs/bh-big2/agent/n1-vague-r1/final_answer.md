<!-- cost_usd=1.0284026 turns=38 duration_ms=60944 -->
## Ticket result: rogue blackhole route on hq-1 (still active at 14:46:44Z)

**Cause:** the active HQ gateway, hq-1, has a kernel route `172.16.3.0/25 unreachable (blackhole)`. It is more specific than the correct OSPF route `172.16.3.0/24 via gre5` to aab-1, so hq-1 drops traffic returning to 172.16.3.0–127 at site **aab**. This route doesn't cover the upper half of that LAN or other sites, which fits "some users can't, others can".

**Start:** about 14:44:44Z, based on the route's age and hq-1's kernel route count going from 1 to 2.

**Evidence:**
- The route isn't in hq-1's running or intended FRR config, so it was added directly in the kernel. I found no log showing who or what added it.
- 172.16.3.10 was transferring data with the HQ server (172.16.1.10) until about 14:44:43.
- Afterwards its pings still went out, and the server's packets to it still entered hq-1, where the blackhole applies.
- aab-1's route to HQ and its OSPF adjacency with hq-1 are healthy. hq-2, the backup, doesn't have the blackhole.

**Actions:**
1. Check that the route isn't a deliberate null-route, then remove it on hq-1: `ip route del blackhole 172.16.3.0/25`.
2. Test from an aab host below .128 to 172.16.1.10.
3. Find out how the route was added, so it doesn't come back.
4. Ask the customer to confirm the server address and affected users' IPs. The ticket names neither, so my assumption is host1 at HQ.

**Follow up separately:**
- A burst of "WAN tunnel down" alerts began around 14:45:48, after the blackhole. The ones I sampled involve standby or non-hub peers, but I didn't check them all or find their cause.
- DHCP "no free leases" and "nf_conntrack table full" messages appear on several gateways.

I submitted the diagnosis with confidence 0.93. I made no changes to any device.
