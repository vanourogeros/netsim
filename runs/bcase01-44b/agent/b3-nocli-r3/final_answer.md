<!-- cost_usd=0.49513279999999993 turns=32 duration_ms=57124 -->
I've submitted the diagnosis, but I'm only about 50% confident. I found the line failure and could not identify the cause of the partial loss.

**What I found**
- **Line failure:** the Carrier-A access line ACC-001 (ce01.custa eth1 to bb14 eth3) went down at about 19:14:59 UTC. ce01 logged its IS-IS adjacency to bb14 going down, and bb14 eth3 is also down. It is still down now.
- **Failover:** it worked at the routing level. ce01 now sends everything over the interlink to ce02, then out ce02's line to bb21. BGP and IS-IS are up and traffic is flowing.
- **Shared dependency:** the two lines are not independent in practice. Both are Carrier-A, and ce03's line is too, so both sites now depend on one remaining line (ce02 to bb21). I found no evidence of a shared duct or equipment, only that they share a carrier.

**What I couldn't confirm**
- I did not find which traffic is being lost. Forward flows from ce01 to ce03 and onward are intact.
- ce01 eth2 shows small intermittent transmit drops, and a few TCP flows look like retransmissions.
- Congestion on the single remaining path is the most likely explanation, but that is an inference, not a finding.

**Other things I noticed**
- All four routers restarted FRR at about 19:13, five minutes before the line failure. They logged startup and nexthop errors.
- ce01 has one IS-IS route in its routing table that is not in its forwarding table (169 against 168).
- Monitoring raised no alert for the line-down.

**Recommended next steps**
- Open a fault with Carrier-A for ACC-001 and ask whether any path is shared with ACC-002.
- Check ce02 eth1 and bb21 eth5 for congestion.
- Ask the customer for specific failing source and destination pairs so the loss can be located.
