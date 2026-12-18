<!-- cost_usd=0.4529956000000001 turns=33 duration_ms=67209 -->
The outage is a line fault on ACC-001, the Carrier-A access line between ce01.custa eth1 and bb03 eth3. I could not explain why the failover is incomplete, so my confidence in the diagnosis is only about 0.5.

- **Fault:** The line went down at about 00:32 UTC on 2026-12-16 and was still down at ticket time. It is down on both ends, with 0 bps and no errors or discards beforehand. That points to the line or carrier, not the routers.
- **Rest of the network:** The other access lines (ce02 to bb04, ce03 to bb06) and the core links are all up. IS-IS routes look sane. ce01 now reaches the other sites through its interlink to ce02.
- **Incomplete failover:** I did not find the cause. Traffic is lopsided. ce01 eth3 sends the client about 1.3 Mbps but receives only about 0.1 Mbps. ce02 and ce03 receive 1.3–2.2 Mbps on their access lines but send under 80 kbps. That may be the "much does not pass" symptom, but I did not isolate it.
- **Diversity:** The "different routes" claim is undocumented. In Ciena, the bb02–bb03 and bb06–bb01 transport services both end on shelf REB5-6500-B, and both are unprotected. I couldn't retrieve the optical path behind the three access lines, so a shared node is possible but unconfirmed.
- **Router logs:** They only start at 00:30 UTC, when all the routers restarted, so I have nothing from before the outage.

I submitted these actions:
- Raise a fault with Carrier-A on ACC-001 and ask for the physical routes of all three access lines.
- Check the interlink and the ce01, ce02 and ce03 paths for the asymmetry.
- Get example failing flows from the customer.
- Confirm that ce01 eth1 recovers once the line is restored.

Separately, many unrelated Zabbix problems are open for other customers' ce0xx peers. The NetBox changelog also shows interlink edits for ce01/ce02 dated 2026-12-18, after the ticket time. I did not check whether those relate to this issue.
