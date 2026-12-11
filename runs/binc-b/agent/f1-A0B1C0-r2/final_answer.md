<!-- cost_usd=0.3327599 turns=31 duration_ms=59729 -->
I've submitted the diagnosis, but I only have partial evidence. My confidence is about 0.45. I never confirmed why traffic is being dropped.

- **What's down:** Access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 11:17:51 UTC. It was still down when I checked at 11:19:41. The IS-IS adjacency dropped, bb03 logged "Network is down" on eth3, and Zabbix raised link-down on both ends.
- **Why failover is incomplete:** The two lines probably aren't independent. The bb02–bb03 and bb06–bb01 backbone circuits both terminate on the same Ciena shelf, REB5-6500-B, and both are unprotected. ce03's line and ce01's line therefore depend on that shelf. ce01 is now running on its interlink to ce02, and the access ports on ce02 and ce03 send far less than they receive. That suggests much of the traffic isn't getting through.
- **What I couldn't confirm:** The optical controller shows every REB5 port as up, and the service trail query failed. I couldn't identify the failed element, the cause of the ACC-001 outage, or why the surviving path drops traffic. I also didn't check the routing tables.
- **Not part of this ticket:** The Zabbix problem list has many older, unrelated alarms for other customers. bb06's link to ce047.org029 dropped about 80 seconds after ce01's line, but I found no link to this ticket.

Recommended next steps:
1. Open a fault with Carrier-A for ACC-001 and ask for the physical route of ACC-001 and ACC-003.
2. Check REB5-6500-B directly for alarms, optical power and errors.
3. Check counters and routes on ce01, ce02, ce03, bb03, bb04 and bb06.
4. Record the real cabling and diversity in NetBox, which currently has none.
