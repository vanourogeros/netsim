<!-- cost_usd=0.48046130000000004 turns=35 duration_ms=59993 -->
The carrier link failure is still ongoing, but I couldn't find why the customer's large transfers are slow, so my confidence is low (about 35%). I submitted the diagnosis on that basis.

- **Link down:** the Carrier-A line ce01.custa eth1 to bb03 eth3 (circuit ACC-001) dropped at 00:35:20 UTC and hasn't come back. bb03 and ce01 both logged the IS-IS adjacency going down.
- **Backup path:** traffic now runs through the ce01 to ce02 interlink and then ce02 to bb04. That path and its core links show up, with no errors or discards in Zabbix.
- **No cause found for the slowness:** I found no routing or LDP errors after 00:35, and the MTUs look consistent. I couldn't check whether the two lines share fibre or an optical shelf, because the Ciena trail queries failed with "response truncated". bb04 eth2 and bb06 eth3 do seem to land on the same Ciena shelf (EAP7-6500-B), which would be a shared risk, but that's unconfirmed.
- **Side finding:** FRR restarted on the routers at about 00:30:54 UTC, roughly 4.5 minutes before the drop, and routing reconverged at 00:31.

Recommended next steps:
1. Open a fault with Carrier-A on ACC-001 and ask for their fibre route and diversity details for ACC-001 and ACC-002.
2. Retry the Ciena service trails to check for a shared shelf or span.
3. Run large-packet tests with the DF bit set across the failover path to rule out an MTU problem.
4. Check utilisation and queue drops on ce02 eth1, bb04 eth3 and the interlink for congestion.
