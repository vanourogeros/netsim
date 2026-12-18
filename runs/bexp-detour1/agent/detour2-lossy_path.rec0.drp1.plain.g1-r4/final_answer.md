<!-- cost_usd=0.4549136000000001 turns=41 duration_ms=88187 -->
I've submitted the diagnosis, with low confidence (0.45). The access-line outage is confirmed, but I haven't found the cause of the slow transfers.

**Confirmed**
- Carrier-A access line ACC-001 (ce01 eth1 to bb03 eth3) went down at about 00:35:20 UTC on 2026-12-16. The IS-IS adjacency dropped, and Zabbix shows both ends down.
- ce01 now reaches ce03 only through the interlink to ce02, then ce02's access line to bb04.
- The interlink port ce01 eth2 shows about 28–49 outbound discards per second.
- bb04 reaches ce03 over two equal-cost links, to bb05 and to bb06. Both bb04 ports terminate on the same Ciena 6500 optical shelf, AAM7-6500-B. So the two lines are not as separate as the customer believes, and I can't see inside that shelf.

**Inferred, not verified**
- Small tests pass while large transfers stall. That pattern fits a size-dependent drop on the failover path: an MTU mismatch, a policer or shaper on the interlink, or a lossy member of the equal-cost pair.
- The bb04 to bb05 to bb06 byte rates also suggest loss near bb05, but they aren't clean enough to prove it.

**Status:** probably still ongoing. At 00:37 the line was still down and the discards were still running.

**To confirm:**
1. Send don't-fragment pings of increasing size, hop by hop, from ce01 and ce02 toward ce03. I couldn't run these because ping isn't in the command library.
2. Ask Carrier-A to test ACC-001.
3. Check the Ciena shelves for frame-size limits and errors.

I also couldn't read the Ciena service trail (500 error, response truncated).
