<!-- cost_usd=0.6999511 turns=56 duration_ms=86536 -->
The primary line for site 1 is down, and the cause appears to be on our side, not the carrier's. The bb03 port facing ce01.custa (eth3, circuit ACC-001) is administratively down, and it is still down now.

**What happened**
- **Primary line:** the link dropped at 11:17:51 UTC. On bb03, eth3 has no UP flag, which means the port is disabled on bb03 itself. ce01's eth1 is still enabled but has lost carrier, which is what a shut far end looks like.
- **Rerouting:** this worked. Traffic now goes ce01 → ce02 → ACC-002 → bb04, and bb04 splits it across its links to bb05 and bb06, then on to bb06 → ce03. Routes and labels are correct in both directions.
- **Customer impact:** this is real and ongoing. Client traffic at site 1 fell from about 30–50 Mbps to about 1 Mbps after the failover.

**The MTU theory is not confirmed**
- Every link on the backup path is set to 1600 bytes (access links and the ce01–ce02 interlink) or 9100 (core). The client ports are 1500, so a 1500-byte packet with MPLS labels still fits.
- Error and discard counters are 0 on every interface along the path, and the optical services are up.
- That leaves the carrier's frame size on ACC-002, or a setting in the optical layer, which our tools can't show. I couldn't test it myself because no ping or traceroute commands are available.

**"Different routes" is only partly true.** Both access lines are from Carrier-A. Both of bb04's core links also go through the same pair of optical shelves (AAM7/EAP7).

**Next steps**
1. Find out why bb03 eth3 is down, for example a change or maintenance around 11:17:51, and bring it back up. That restores the primary path.
2. Finish the MTU test with pings that can't be fragmented, at sizes from 1400 to 1600 bytes, from site 1 to site 2. bb04 splits traffic, so check both routes (via bb05 and via bb06).
3. Ask Carrier-A for the maximum frame size on ACC-002 and for the physical routes of both lines.

Confidence is moderate (0.6). Separately, ce047.org029 lost its access link on bb06 at 11:19:13; that is not related to this ticket.
