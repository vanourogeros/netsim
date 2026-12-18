<!-- cost_usd=0.3261124999999999 turns=20 duration_ms=51062 -->
I've submitted the diagnosis, but I only found half of the problem. I couldn't find which hop is dropping packets, so confidence is low (0.4).

- **Confirmed:** ce01.custa's access line to bb03 (circuit ACC-001, Carrier-A) went down at about 00:35:20 UTC on 16 Dec. IS-IS dropped on both ends and Zabbix shows link-down on both. The problem is still open.
- **Failover path:** ce01 now reaches the backbone through the interlink to ce02, then ce02's line to bb04 (ACC-002). From there it crosses the core to bb06 and ce03.
- **Packet loss:** the loss is uniform (about 1 in 6 at every size). That points to a degraded physical or transport hop, not MTU or the customer's firewalls. It fits the stalled large transfers and the small tests that mostly pass.
- **Where I looked:** Zabbix shows 0 errors and 0 discards on bb04 eth3, bb06 eth3 and the ce01/bb04 ports I checked. The Ciena optical ports on bb04–bb06 are all up. The Ciena data has no PM counters (FEC, BER, OSNR), so none of this clears those hops. The loss is probably on a hop we can't see, such as the carrier or optical transport (bb04–bb06 through the AAM7/EAP7 6500 line) or ACC-002. That is inferred, not verified.
- **Diversity:** both access lines are Carrier-A, so the "different routes" claim is unverified.

To locate the hop, run a sustained segment-by-segment ping from ce01 (to ce02, bb04, bb06, then ce03). Pull optical PM data on the AAM7/EAP7 line. Ask Carrier-A about the ACC-001 outage and whether ACC-001 and ACC-002 share a duct or equipment.

I also noticed many unrelated open BGP and link-down problems on other customers, and a mass daemon restart around 00:30 UTC. I didn't investigate either.
