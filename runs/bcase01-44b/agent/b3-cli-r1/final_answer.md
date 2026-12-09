<!-- cost_usd=0.4232355 turns=23 duration_ms=41534 -->
Diagnosis submitted. It is only partly pinned down: I found the line outage, but not the exact cause of the partial loss.

- **Cause:** ce01.custa's access line (ce01 eth1 to bb14 eth3, circuit ACC-001, Carrier-A) went down at about 19:14:59Z. ce01 logged the IS-IS adjacency to bb14 dropping at 19:14:59.6, and bb14 logged "Network is down" on eth3. No monitoring alert was raised for it.
- **Failover:** ce01 now sends everything through the interlink to ce02 and out ce02's single line to bb21 (ACC-002). That line is also Carrier-A, so both lines may share a duct or route, which would fit the customer's "different routes" belief. NetBox holds no data on physical routing, so I couldn't check this.
- **Current state:** the ce01 line is still down at 19:18Z. IS-IS and BGP are up on both routers.
- **Partial loss:** I could not confirm what is dropping the traffic. The best-supported explanation is congestion and drops on the single remaining path: ce01 eth2 shows sporadic tx drops, and bb21 eth5 shows 12–15 KB of transmit backlog under bursts. An MTU problem on the interlink is possible but unconfirmed. Both interlink ends have `no isis hello padding` and `lsp-mtu 1400`.
- **Confidence:** 0.5.

Other findings I noted but don't think caused this ticket:
- Several routers (ce01, ce02, bb14, bb21) restarted FRR at about 19:13, a minute and a half before the line fault.
- Two brief BGP OPEN failures at startup (ce02 with bb02, bb21 with bb03) recovered within seconds.

Recommended next steps:
1. Raise ACC-001 with Carrier-A.
2. Ask Carrier-A whether ACC-001 and ACC-002 share a duct or route.
3. Test the ce01/ce02 interlink with large pings for MTU or one-way loss.
4. Check capacity on the bb21 eth5 line.
5. Add an alert for access-line down on CE routers.
