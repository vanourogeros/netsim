<!-- cost_usd=0.8835568 turns=56 duration_ms=103490 -->
I've submitted the diagnosis. The access line ACC-001 is still down and was most likely shut on our side at bb03, not cut on the carrier side. I couldn't find what is causing the partial traffic loss: the failover path looks healthy in the data.

**What's down and why:** ACC-001 (ce01.custa eth1 ↔ bb03 eth3) went down at 11:17:51Z and is still down.
- On bb03, eth3 has no UP flag, which means the port is disabled at the OS level. It wasn't shut in the router config.
- ce01 eth1 is still enabled but has lost signal, so it only lost the link because bb03's end went down.
- Both ends dropped in the same millisecond. Nothing in the logs, NetBox change log or optical controller suggests a line break.

**Failover:** routing moved over within seconds.
- Site A now reaches site B through the ce01–ce02 interlink, ce02, ACC-002 and bb04.
- From bb04, traffic is split over two core paths to bb06 (direct, and through bb05).
- MPLS labels and MTU are consistent along the path, and there are no errors or discards.

**The partial loss:** this part is not confirmed. My best guess is that the customer's firewalls are dropping sessions now that return traffic goes over the interlink. I can't prove it from what I have. I've set confidence at 0.55 because of this.

**About "different routes":** the two access lines do end on different routers (bb03 and bb04). But both of bb04's core links towards site B run over the same two optical shelves (AAM7 and EAP7), so the backup path has a shared weak point. Both optical services are up at the moment.

**Next steps:**
1. Find out who or what disabled bb03 eth3 (maintenance, a manual shutdown or automation) and bring it back up.
2. Confirm ce01 routes to site B directly through bb03 again and that the customer's traffic recovers.
3. If loss continues after that, ask the customer for example failing flows (source, destination, port).
4. Review the shared optical path if the customer was promised diverse routes. Also record both circuits' end points in NetBox, which currently has none.

The other open alarms in Zabbix are for other customers and aren't related to this ticket.
