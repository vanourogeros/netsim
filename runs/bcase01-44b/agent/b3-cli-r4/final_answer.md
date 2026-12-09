<!-- cost_usd=0.5543884 turns=38 duration_ms=64168 -->
Diagnosis submitted. I found the line failure but not the cause of the customer's partial traffic loss.

- **What failed:** Access line ACC-001 (ce01.custa eth1 to bb14 eth3, Carrier-A) went down at about 19:14:59 UTC. Only ce01 and bb14 lost an IS-IS adjacency, so it is a single-line failure and not a backbone event.
- **Failover:** It worked at the control plane. ce01 now reaches the network through the ce01–ce02 interlink and ce02's line to bb21. IS-IS, LDP and all three BGP sessions on ce01 are up. Traffic from site 1 reaches ce03 (172.20.2.10) on that path. The interlink has no errors and MTU is 1600 on both ends.
- **What I couldn't confirm:** I found no routing fault or MTU problem that explains "much traffic does not pass". The loss may have been only the seconds around the cutover. Whether ACC-001 and ACC-002 share a physical path is also unconfirmed.
- **Still ongoing:** ACC-001 is still down, and all site 1 traffic now depends on ACC-002 and the interlink.
- **Confidence:** About 0.55. All devices restarted around 19:13, so telemetry history is only about 5 minutes.

Next steps:
1. Open a ticket with Carrier-A for ACC-001 and ask whether it shares a duct with ACC-002.
2. Get specific failing flows from the customer, and run large-packet pings across the interlink to rule out MTU. `no isis hello padding` on the interlink would hide an MTU mismatch from IS-IS.
3. Find out why ce01, ce02 and bb14 restarted around 19:13. Also find out why monitoring raised no alert for this event.
