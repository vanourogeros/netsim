<!-- cost_usd=0.47356680000000007 turns=32 duration_ms=67761 -->
I've submitted the diagnosis, but my confidence is only about 40%. I found the outage but not the cause of the partial loss.

- **Outage:** Carrier-A access line ACC-001 (bb03 eth3 to ce01.custa eth1) went down at about 11:17:51 UTC. The IS-IS adjacency dropped then, and Zabbix has an open link-down on both ends. It was still down when I picked up the ticket.
- **Failover:** ce01 now reaches ce03 through the interlink to ce02, then ACC-002 to bb04, then bb05 or bb06 to ce03. The routes I checked on ce01, ce02, bb04, bb05, bb06 and bb01 are consistent. The Ciena optical ports are all up, and I saw no interface errors or discards.
- **Symptom:** After the failure, site-to-site traffic is heavily one-directional. ce02 sends only about 49 kbps toward bb04 but receives about 1.4 Mbps. ce01's client port now receives about 117 kbps, down from about 1.7 Mbps. Most traffic is not getting through even though routing looks healthy.
- **Unexplained:** I couldn't find what is dropping the traffic. I also couldn't confirm that the two lines take different routes, because NetBox has no circuit terminations or path data for ACC-001 to ACC-003.
- **Suggested next steps:**
  - Ask Carrier-A for the cause and restoration time of ACC-001, and for the physical routes of both lines.
  - Test loss and MTU along the ce01–ce02–bb04 path.
  - Check ACC-002 for policing or shaping.
  - Check ce01 and ce02 for policy that depends on eth1 being up.

I also noted several unrelated long-standing CE BGP and link-down alarms, and that all routers restarted at about 11:16:30 UTC.
