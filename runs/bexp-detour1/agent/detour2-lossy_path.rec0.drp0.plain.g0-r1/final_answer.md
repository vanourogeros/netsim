<!-- cost_usd=0.39396840000000005 turns=25 duration_ms=53633 -->
I've submitted the diagnosis, but I only found half the answer. I'd put my confidence at about 0.4.

- **What's wrong:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:35 UTC on 16 Dec. It had flapped before that. The IS-IS adjacency between ce01 and bb03 went down at 00:32:15, came up at 00:34:20 and dropped again at 00:35:20. ce01's BGP sessions also dropped and recovered.
- **Why the failover is incomplete:** ce01 now reaches the backbone only through the ce02 interlink and ACC-002 (ce02 to bb04). The counters show all of ce01's traffic on that path. Both lines are Carrier-A circuits in NetBox. I couldn't confirm that the two lines are actually diverse.
- **Still present:** At 00:37 ce01 eth1 was still down, with 0 bps in and out. I found no telemetry after 00:36.
- **Not established:** I did not find the cause of the slow transfers. I ruled out MTU (1600 on all the interfaces I checked) and interface errors or discards. The BGP, IS-IS and LDP sessions on ce02 and ce03 are up. The Ciena inventory has no service for these access lines, so I couldn't check the carrier path. The likely contributors are the flapping line, re-convergence, and everything sharing the single ACC-002 and interlink path.
- **Other finding:** FRR restarted on ce01, ce02, bb03, bb04, bb05 and bb06 at about 00:30:54. I don't know why.

Next steps are to open a Carrier-A ticket for ACC-001 and ask for the physical routes of both lines. Check the optics on bb03 eth3 and ce01 eth1. Test throughput on ACC-002 and the bb04 to bb05 to bb06 transport links. Find out why FRR restarted.
