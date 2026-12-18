<!-- cost_usd=0.31535539999999995 turns=30 duration_ms=58238 -->
The ce01.custa outage is still ongoing, and I couldn't confirm why failover is incomplete. I've submitted the diagnosis with confidence 0.5.

- **Fault:** The access line ACC-001 (Carrier-A, ce01.custa eth1 to bb03 eth3) went down at about 00:32:15Z on 2026-12-16. bb03 logged "Network is down" on eth3 and lost its IS-IS adjacency to ce01 at that moment.
- **Still down:** The Zabbix link-down triggers on both ends are still open and I found no recovery event. I only used logs and monitoring, so I did not check live router state.
- **BGP:** ce01's BGP sessions to bb01 and bb02 timed out at 00:32:21 to 00:32:27 and came back at 00:33:17 and 00:33:28. ce01 is therefore reaching the backbone by another path.
- **Other lines:** ce02 and ce03 show no link-down triggers.
- **Incomplete failover:** My best explanation is a shared-risk problem, but I did not prove it. The two Ciena backbone services I could read (bb02-bb03 and bb06-bb01) both terminate on the same optical shelf, REB5-6500-B. That undercuts the assumption that the lines take different routes. Both services still report up in Ciena, so I saw no direct fault there.
- **Gaps:** NetBox has no circuit terminations for the access lines, Ciena has no records for them, and the service trail query failed.

I recommended these next steps:
- Escalate to Carrier-A on ACC-001 and ask for the route and shared-risk groups for ACC-001, ACC-002 and ACC-003.
- Check IS-IS, BGP and LDP state on the custa routers and their bb neighbours.
- Check the optical layer on REB5-6500-B.
- Correct the NetBox circuit records.

Other items in the diagnosis: many older unrelated Zabbix problems are open, and all devices restarted their routing daemons at about 00:31Z. NetBox also shows custa interlink edits dated 2026-12-18, later than the ticket time.
