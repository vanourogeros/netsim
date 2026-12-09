<!-- cost_usd=0.5055932000000001 turns=23 duration_ms=53307 -->
**Diagnosis submitted. The problem is probably still present, with moderate confidence (0.55).**

- **Cause:** The carrier access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) failed at about 18:55:37–40Z. Both ends went down together, and the IS-IS adjacency between them dropped at 18:55:37. No configuration change explains it, since NetBox shows nothing after 17:42. No monitoring alert fired for the outage.
- **Failover:** ce01 now reaches the backbone only through the interlink to ce02 and ce02's own line to bb04. Failover took about 70 seconds. The LDP session on ce01 came back at 18:56:50 and BGP at 18:56:52–53, so traffic was black-holed or partly lost in that window.
- **Current state:** Traffic flows in both directions again from about 18:57. The interlink shows small ongoing transmit drops and queue backlog under 5–20 Mbps bursts, so some loss may remain. There is also no redundancy until ACC-001 is restored.
- **Not confirmed:** The "different routes" assumption is doubtful. Both access lines attach to adjacent nodes (bb03 and bb04) on a single ring, so they may share a physical path. NetBox has no physical routing data to check this. The interlink has "no isis hello padding" set, which can hide an MTU mismatch, so large packets could be dropped while the IS-IS hellos still pass. I could not test either point.

**Recommended next steps:**
1. Open a fault with Carrier-A for ACC-001 and ask for the physical routing of both lines.
2. Run large don't-fragment pings across the interlink and verify its real MTU and capacity.
3. Check the LDP and BGP state on ce01, ce02, bb03 and bb04.
4. Add alerting for access-line loss.

Other items I noticed are in the submitted findings. The main ones are that every router restarted its FRR daemons at 18:54:22, and that bb01 sent BGP hold-timer-expired notifications at 18:55:06, before the line failed.
