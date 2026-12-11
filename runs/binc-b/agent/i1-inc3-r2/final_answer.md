<!-- cost_usd=0.3371718 turns=19 duration_ms=40992 -->
The backbone link from bb02 to bb03 (bb02 eth2) has been dropping packets in that direction since about 11:26:09 UTC, and it was still dropping them when I took the ticket at 11:27.

**What the data shows:**
- **When it started:** outbound discards on bb02 eth2 were 0 for the whole previous hour. Since 11:26 they show short bursts of 249/s and 173/s, then 12/s, 54/s and finally 222/s in the latest sample.
- **Not congestion:** in the hour before, this 10G port sent 20–35 Mbps with no loss. Now it drops 222 packets/s while sending only about 1 Mbps. During bursts, loss looks like roughly 25%.
- **Not a cabling or hardware fault:** every backbone interface shows 0 errors, the link is up, and no other backbone interface has discards. The bb03→bb02 direction (about 21 Mbps) is clean.
- **Most likely cause:** a new rate limit, shaper or forced packet loss on bb02's outbound side toward bb03. I couldn't confirm this on the router: `show interfaces queue eth2` returned "device queue not found" and `show class-of-service interface eth2` timed out.
- **Why customers notice it:** custb (ce05 on bb02) and custa (ce01 on bb03) both use this link. Losing packets in one direction makes transfers slow down and stall.
- **Why no alarm:** the link stays up and Zabbix has no trigger on discards.

**Next steps:**
1. On bb02, inspect the outbound queueing/policy on eth2 and look for any change around 11:26 UTC. Remove the rate limit or loss if you find one.
2. Until then, consider raising the IS-IS metric on bb02–bb03 to steer traffic away from it, e.g. via bb01–bb06–bb04, which show no discards.
3. Afterwards, confirm discards on bb02 eth2 are back to 0 and both customers' transfers are back to normal speed.
4. Add a Zabbix trigger for sustained outbound discards.

**Other findings, probably unrelated:** all six backbone routers restarted their routing software at about 11:16 and re-converged. bb02's BGP session to ce03.custa dropped and recovered between 11:21 and 11:22. Both happened before the drops started. The other open Zabbix problems are on unrelated customer routers and are weeks to months old.

I'd put my confidence at about 75%, mainly because I couldn't see the outbound configuration on bb02.
