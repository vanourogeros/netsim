<!-- cost_usd=0.7711287000000001 turns=35 duration_ms=90417 -->
I've submitted the diagnosis. The cause is a carrier line outage, and the problem is only partly resolved.

- **Cause:** access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 17:44:30Z. ce01 and bb03 both saw it at the same moment, and the line is still down.
- **Failover:** the only other path is ce01's interlink to ce02, then ce02's own line (ACC-002) to bb04. It took about 70 seconds to take over, because ce01's BGP sessions timed out at 17:44:38. LDP over the interlink only came up at 17:45:38 and BGP re-established at 17:45:46. Until then, traffic from the ce01 site was black-holed.
- **Now:** flows from the ce01 site reach ce03 and the custb hosts, and replies come back via ce02. There was brief packet loss on ce01 eth2 while traffic moved over.
- **Not confirmed:** some return flows from 172.20.2.10 appear at bb04 but not at ce02. That may just be flow sampling (1 in 100), or loss on the bb04 to ce02 leg. I couldn't settle it, so confidence is 0.6.
- **Redundancy:** the site is now on one line plus the interlink, with no spare.

Recommended next steps:
1. Escalate ACC-001 to Carrier-A and ask whether it shares a conduit with ACC-002.
2. Have the customer re-test a specific failing flow so we can trace it through bb04 and ce02.
3. Shorten failover: the 9-second BGP hold timers expired before the interlink path was usable.
4. Fix monitoring: no alert fired for the outage, and the adjacency-count metric reads 0 on every device.
