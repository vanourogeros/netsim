<!-- cost_usd=0.801463 turns=38 duration_ms=68294 -->
I've submitted the diagnosis. The ticket is not fully resolved, and my main finding is an inference I couldn't confirm.

**What happened:** The carrier line ACC-001 (ce01.custa eth1 to bb14 eth3) went down at 19:00:15Z. The IS-IS adjacency dropped on both ends, bb14 logged "Network is down", and ce01 eth1 shows oper=down from that moment. No monitoring alert was raised for it. As of 19:02 the line was still down.

**Why failover is incomplete:** ce01's traffic now crosses the ce01–ce02 interlink and leaves via ce02's line to bb21. IS-IS, BGP and LDP all stay up, and small packets (ICMP, TCP handshakes) get through. The interlink is probably the weak point. Both ends have `no isis hello padding`, which is often used to hide an MTU mismatch. NetBox documents the link at 1600, but the real MTU may be smaller, probably 1500. ce01 eth2 and ce02 eth2 show tx drops with a backlog of about 1490 bytes, which fits full-size packets being dropped. I couldn't run a direct MTU or ping test, so I put confidence at 0.4.

**On "different routes":** The failed-over traffic all leaves through ce02's access line, so there's no independent second path. I found no shared physical route between the two lines, but the telemetry can't rule one out.

**Other points:**
- The customer's two sites may be ce01 and ce03 (custa's third site) rather than ce01 and ce02. 172.21.1.0/24 behind ce02 carried no flows in the last 30 minutes, so please confirm with the customer.
- The 18:58 start-up warnings and the BGP resets at 18:59 look like noise and are unrelated to this ticket.

**For the engineer on duty:**
1. Raise the fault on ACC-001 with Carrier-A and ask whether ACC-001 and ACC-002 share a duct or aggregation node.
2. On ce01 and ce02, check the real interlink MTU with don't-fragment pings at 1472, 1500 and 1572 bytes, and fix it to match the documented 1600.
3. Once the MTU is fixed, remove `no isis hello padding` from both eth2 interfaces.
4. Tell the customer that large packets may be dropped until the line is back.
