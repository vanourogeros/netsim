<!-- cost_usd=0.5787617999999999 turns=36 duration_ms=60515 -->
**Diagnosis:** The carrier line ACC-001 (ce01.custa eth1 to bb14 eth3) went down at about 19:00:15Z and is still down. The cause is probably on the carrier side. ce01's counters show zero traffic and it has no IS-IS adjacency to bb14. bb14 logged "Network is down" on eth3 at the same moment.

**Failover:** ce01 now reaches the whole network only through the interlink to ce02, then through ce02's line to bb21. Its BGP sessions are up, and I saw sampled flows from ce01 reaching ce03.custa.

**Not found:** I found no drops or errors on ce02, bb20 or bb21. I also could not confirm why the two lines are not diverse. The customer's lost traffic has no confirmed cause, so I submitted with confidence 0.5.

**Restart:** Every device restarted at about 18:58:35, so routing was still settling when the line failed. That may explain some of the early loss.

**Next steps:**
- Open a ticket with Carrier-A for ACC-001 and ask for the physical route of both lines (ACC-001 and ACC-002), including any shared duct.
- Run bidirectional ping and TCP tests between the custa sites with large and small packets. The `no isis hello padding` setting on the interlink hints at a possible MTU limit.
- No alert fired for this outage in the last 24 hours, so add one.
