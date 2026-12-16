<!-- cost_usd=0.4385042 turns=30 duration_ms=62530 -->
I submitted the diagnosis, but I did not find the cause of the packet loss. Confidence is low, about 0.3.

- **Link outage:** The Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32 UTC. IS-IS recovered briefly at 00:34:20 and dropped again at 00:35:20. The link-down alarms are still open on both ends, so the problem is probably still present.
- **Failover path:** ce01's BGP sessions reset and came back through bb01 and bb02. Traffic now goes ce01 to ce02, then bb04, bb05 and bb06 to ce03. That path carries about 10 Mbps.
- **Loss not located:** Error and discard counters read 0 on the bb04, bb05, bb06 and CE ports I checked. The Ciena services I could see report up, but the Ciena data had no optical performance counters. A trail query failed, and an IS-IS route check on ce01 timed out.
- **Hypothesis:** The loss may be silent loss on one hop of the bb04–bb05–bb06 path. The two lines may also share a carrier route, but I couldn't confirm that.

The recommended next steps are to:
- open a fault with Carrier-A for ACC-001;
- run a long ping from ce01 and ce02 to ce03 to find the lossy hop;
- pull optical performance data on the core links;
- consider steering traffic onto the direct bb04–bb06 link.

I also noted unrelated open BGP-down alarms on bb01 and bb02 for other customers.
