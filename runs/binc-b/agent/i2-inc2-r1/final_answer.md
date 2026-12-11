<!-- cost_usd=0.2730973 turns=25 duration_ms=38260 -->
Customer custb's server 172.20.4.10 is unreachable because the router at that site, ce05.custb, is throwing away the traffic for it. The problem is still going on.

**Cause:** ce05.custb has a kernel route `172.20.4.0/25 unreachable (blackhole)` that was added at about 11:23:31 UTC. That range is narrower than the server LAN 172.20.4.0/24 on eth2, so the router uses it first and drops everything for 172.20.4.0–127, including the server.

**Evidence:**
- **Rest of the path is fine:** ce04.custb and bb02 both still send 172.20.4.0/24 to ce05 (next-hop 10.255.1.5), so the problem is only on ce05 itself.
- **Router is healthy:** its BGP sessions to bb01 and bb02 are established, IS-IS and LDP are up, ping works, and eth1/eth2 are up with no errors. That's why the customer sees it as "up".
- **Traffic stopped at the same moment:** eth2 carried 10–40 Mbps in each direction until 11:23:29. From 11:23:34 it shows only about 2–4 kbps coming in and about 0 bps going out to the server.
- **Not a routing protocol event:** it's a kernel route, ce05 has logged nothing since 11:17, and NetBox has no change for custb. Most likely someone or something added it by hand on the box.

**Recommended actions:**
1. Remove the route on ce05.custb (`ip route del blackhole 172.20.4.0/25`), after checking with whoever added it.
2. Find out who or what added it at about 11:23:30 so it doesn't come back.
3. Confirm traffic is flowing out of eth2 again and that 172.20.4.10 can be reached from ce04's site.

**Not related to this ticket:** the routers restarted at about 11:16, and there were brief BGP session drops on ce04.custb, ce03.custa and ce047.org029 that recovered right away. Older open alarms belong to other customers. One check on ce05 (the ARP table on eth2) timed out, so I couldn't see it.
