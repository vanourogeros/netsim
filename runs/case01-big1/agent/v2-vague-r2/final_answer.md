<!-- cost_usd=1.1651668 turns=58 duration_ms=118881 -->
## Summary: site aaa is still cut off (as of 10:53:07 UTC)

**What happened**
- Both gateways at site aaa rebooted. aaa-1 stopped forwarding around 10:51:46–50 and its uptime reset at about 10:52:06; aaa-2 reset at about 10:52:16. I don't know why they rebooted.
- aaa-1 is VRRP master again, but all 26 of its OSPF adjacencies have been stuck in ExStart since the 10:52:15 sample. It has no OSPF routes in its forwarding table (219 before the reboot).
- aaa-2 is backup with no OSPF neighbours, so there is no alternative path.
- Applications in **172.16.2.0/24** are unreachable from other sites. Other sites were still sending pings to 172.16.2.10, and I saw no traffic coming from that subnet after the reboot.

**Likely cause (inferred, confidence about 0.8 in the diagnosis)**
The tunnel MTU on aaa-1 is probably now smaller than on its peers, perhaps because a setting didn't survive the reboot. The pattern of ExStart and Exchange states on both ends fits this, and the tunnel monitors show aaa-1's tunnels up. I have no MTU metric or log to confirm it.

**What to do now**
1. On aaa-1, check the GRE tunnel MTU and OSPF neighbour state against hq-1 and aab-1.
2. Fix the MTU, make it persistent, and confirm that adjacencies reach Full and 172.16.2.10 answers.
3. Check aaa-2's MTU before considering a failover to it.
4. Find out why both gateways rebooted (power, hypervisor, on-site work), including asking the customer. The ticket says nothing was changed on their side.

**Separate issue:** about 23 tunnel-down alerts started around 10:51:11, before the reboot. Every pair I checked involves at least one backup gateway. I haven't linked them to this ticket and their cause is unexplained, so they need their own follow-up.

I've submitted the diagnosis. I made no changes to any device.
