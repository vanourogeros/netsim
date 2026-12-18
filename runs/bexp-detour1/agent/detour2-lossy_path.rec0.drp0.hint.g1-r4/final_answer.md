<!-- cost_usd=0.3537273 turns=22 duration_ms=56978 -->
I submitted the diagnosis, but the cause of the loss is not confirmed. My confidence is about 0.4.

**What is confirmed**
- **Outage:** ce01.custa eth1, the access line to bb03 (Carrier-A circuit ACC-001), went down at about 00:32–00:35 UTC on 2026-12-16. It is still down, and the Zabbix problem is still open.
- **Failover path:** ce01 now sends traffic over the interlink to ce02, then bb04, across the backbone to bb06, then ce03.
- **Counters:** I checked ce01, ce02, ce03, bb04 and bb06 in Zabbix. Everything on the path is up with zero errors and zero discards. Ciena shows the bb04 eth3 and bb06 eth3 client ports up.

**What is inferred**
- **Symptom pattern:** Steady loss of about 1 in 6 packets at every size, with big transfers stalling, points to random loss on one hop. It does not look like an MTU or firewall problem.
- **Prime suspect:** The bb04 to bb06 core link runs through the optical equipment (oadm02-b to oadm03-b). My router counters can't clear that hop. A degraded span or a silent re-route there could drop frames without any error or link-down on the routers. I found no optical service for bb04 to bb06 in the Ciena inventory.
- **Second candidate:** The Carrier-A access lines ACC-002 and ACC-003 are third-party equipment and could also be the source.

**Status:** The customer problem is probably still present. I have no telemetry showing the loss has cleared.

**Next steps**
1. Finish the interrupted test, with a sustained sized ping from ce01 and ce02 to ce03. Then ping bb04 to bb06 on its own to separate the access lines, the core and the optical hop.
2. Pull FEC/BER, receive power and any protection-switch or re-route events for the bb04–bb06 optical span.
3. Chase Carrier-A on ACC-001 for a cause and an ETA, and ask whether ACC-002 or ACC-003 had any work.

I also noticed about 15 unrelated CE BGP sessions down in Zabbix, which I did not examine.
