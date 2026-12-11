<!-- cost_usd=0.1453454 turns=20 duration_ms=34073 -->
The likely cause is an MTU mismatch on the access link to ce03.custa (ACC-003). The outage is still going on.

**What I found:**
- **The mismatch:** bb06 eth4 is running MTU 1400, but ce03.custa eth1 (the other end of the same link) is at 1600. NetBox also records 1600.
- **When it started:** bb06 eth4 went down at 11:16:31 UTC and came back at 11:20:56. That looks like someone changed or re-provisioned the interface, although no maintenance is known.
- **What broke:** About 18 seconds after the link came back, at 11:21:14, ce03 lost its BGP sessions to both bb01 and bb02. Both sides logged "Hold Timer Expired". The sessions are still stuck in Connect.
- **What still works:** The link, IS-IS, LDP and ping are all up. The route to bb01's loopback is still learned over IS-IS. Small packets get through, but large BGP updates are probably being dropped at the 1400-byte hop. That stalls the session until it times out.
- **Customer impact:** Without BGP, ce03 has no customer routes. Site custa-s2 (LAN 172.20.2.0/24) is unreachable, and ce03 is sending 0 bps out its LAN port.

**Not confirmed:** I didn't run a large-packet ping to prove the MTU drop. I also couldn't check syslog because the log store reports its table missing.

**What to do:**
1. Set bb06 eth4 back to MTU 1600, then check that both BGP sessions come up and stay up.
2. Confirm with a 1500-byte ping from ce03 to 10.255.0.1 with "don't fragment" set.
3. Find out who changed bb06 eth4 between 11:16 and 11:20 UTC, and check its other access interfaces for the same change.
4. Get the log store fixed.

The other open Zabbix alarms on orgNNN customer routers are older and unrelated to this ticket.
