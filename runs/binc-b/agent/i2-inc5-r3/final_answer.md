<!-- cost_usd=0.2171963 turns=11 duration_ms=32832 -->
I've submitted the diagnosis. Backbone router bb05 restarted unexpectedly at about 11:31:26 UTC and was out for about 75 seconds. It has recovered, but I couldn't find why it restarted.

**What happened**
- **11:31:26:** bb01 and bb02 dropped their BGP sessions to bb05 ("Peer closed the session"). bb04, bb06 and ce04.custb lost their IS-IS adjacencies to bb05 with "circuit is being brought down", which means bb05 shut its side down rather than the links failing.
- **11:31:30 – 11:32:05:** Zabbix showed bb05 unreachable by ping.
- **11:31:33:** ce04.custb's BGP sessions to bb01 and bb02 timed out because its path ran through bb05.
- **11:32:01:** bb05 came back. IS-IS returned within about a second.
- **11:32:37 – 11:32:45:** BGP to bb01 and bb02 came back up, and ce04.custb's sessions recovered at 11:32:38.

bb05's uptime now reads 61 seconds, so the whole router restarted; this wasn't a link fault.

**Current state**
- BGP, IS-IS and LDP are all up, interfaces are clean and traffic is flowing.
- bb05 has no open alarms.
- The earlier bb05 alarms at 11:16 came from the whole network starting up at the same time, so they aren't part of this incident.

**Why it's still open:** bb05 logged nothing in the minutes before the restart, and NetBox has no matching change record. Unless someone restarted it on purpose, treat it as a crash.

**Next steps**
1. Ask whether anyone restarted bb05 by hand or as maintenance around 11:31 UTC.
2. If not, check the host or container logs for that time (crash dumps, kernel log, out-of-memory kills).
3. Watch bb05's uptime for repeat restarts.
4. Tell customers behind bb05, such as ce04.custb, about the roughly 75-second outage.

**Unrelated:** many CE BGP sessions and access links have been down for days or weeks on bb01, bb02 and bb04. One of them, ce029.org017, is behind bb05: its link is up but its BGP has been down since November. These need their own tickets.
