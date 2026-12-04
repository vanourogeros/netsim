<!-- cost_usd=1.0080235000000002 turns=39 duration_ms=70010 -->
**Cause:** hq-1, the active HQ gateway, has a stray kernel **blackhole route for 172.16.3.0/25**. It overrides the correct OSPF route to site aab (172.16.3.0/24 via aab-1), so hq-1 drops traffic to addresses .0–.127 there. Hosts at .128 and above, and other sites, aren't affected by this route.

**Status:** still ongoing as of 14:46:44Z. The route was added between 14:44:43 and 14:44:48Z, about 2 minutes before the ticket was opened.

**Evidence**
- `show ip route` on hq-1 lists `K>* 172.16.3.0/25 unreachable (blackhole)`. It isn't in hq-1's FRR running or intended config.
- hq-1's kernel route count went from 1 to 2 in that window.
- A UDP session from 172.16.3.10 to the HQ host 172.16.1.10 was last seen at 14:44:43. Afterwards, only ping requests from that aab host to HQ appear in the samples.
- HQ is still sending pings and replies towards 172.16.3.10, which this route would drop at hq-1.
- OSPF between hq-1 and aab-1 is healthy.

**Actions**
1. On hq-1, check the entry with `ip route show 172.16.3.0/25`, then remove it with `ip route del blackhole 172.16.3.0/25`.
2. Find out who or what added it (shell or audit history, automation, blocking scripts). I found no log of it.
3. Confirm with the customer which server and users are affected, and retest from an aab host below .128. The ticket names neither, so I inferred that the server is on the HQ LAN.
4. Don't fail over to hq-2 as a workaround without checking it first. It currently has no OSPF neighbours or remote-site routes.

**Separate follow-up:** WAN tunnel-down alerts, many involving secondary gateways, fired from 14:45:48 to 14:46:43Z and are still open. I didn't establish their cause, and none is the hq-1 to aab-1 tunnel.

I submitted the diagnosis with confidence 0.93. I made no changes to any device.
