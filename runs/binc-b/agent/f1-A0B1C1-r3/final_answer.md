<!-- cost_usd=0.5173716 turns=55 duration_ms=76432 -->
**Diagnosis submitted, confidence 0.4. I found the line failure but not the cause of the partial packet loss.**

- **What's down:** The carrier line ce01.custa eth1 to bb03 eth3 (ACC-001) went down at 11:17:51Z. It was still down when I stopped at 11:19:41Z. Both ends show the link down, and bb03's isisd logged "Network is down" on eth3 at the same moment.
- **Failover path:** ce01 now sends everything through the interlink to ce02, then bb04. From bb04 the route is ECMP via bb05 and bb06 to ce03. The second line carries all of site A's traffic.
- **MTU:** I found no mismatch. The access links are 1600 and the core links are 9100, which matches NetBox. So the work-note theory is unconfirmed.
- **Why the loss is unproven:** I couldn't run ping or traceroute, because neither is in the command library. The Ciena trail queries also failed ("response truncated"). Interface error counters on the three custa routers are 0.
- **Possible shared failure:** The bb02-bb03 and bb06-bb01 optical services both end on shelf REB5-6500-B. Every optical port I could see was up, so I found no fault there. The "different routes" belief for the two lines is still unchecked.

**Next steps:**
1. Get the carrier or field team on the ACC-001 line fault.
2. Finish the end-to-end MTU test with DF-bit pings at several sizes. Test each ECMP branch separately.
3. Check live MTU on bb01 and bb02, which I didn't cover.
4. Re-run the optical trail queries to look for a shared fibre.

I'd keep the ticket open until the primary line is back and a full-size packet test passes.
