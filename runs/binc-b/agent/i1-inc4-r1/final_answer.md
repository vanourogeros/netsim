<!-- cost_usd=0.1081247 turns=12 duration_ms=25219 -->
The problem is still going on: the BGP process (bgpd) on ce04.custb crashed and won't restart, so the customer's routes are no longer announced into the backbone. I've submitted the diagnosis.

- **What happened:** bgpd on ce04.custb crashed at 11:28:51 UTC (the logs show "bgpd state -> down : read returned EOF"). bb01 and bb02 logged ce04 (10.255.1.4) closing the session at the same moment, and 4 BGP routes were removed from ce04's routing table.
- **Why it's still down:** the automatic restart runs every minute and fails each time (11:28:56 and 11:29:57, "Cannot stop bgpd: pid 35 not running" / "Failed to start bgpd!"). Running `show bgp neighbor` on the router at 11:30:11 returned "bgpd is not running". With no BGP sessions to bb01/bb02, the routes to the site are gone and it can't be reached.
- **Why the line looks up:** the line and the layers underneath BGP are healthy. Both interfaces are up with no errors, IS-IS and LDP are up, and the router answers ping. This is a fault in a process on the customer router, not in the line or the backbone. ce05.custb is not affected.
- **Monitoring gap:** Zabbix's BGP checks on ce04 stopped updating at 11:28:49 and still show the sessions as established, so no Zabbix problem is open. The BGP-down alarms at 11:16 were just ce04 and ce05 starting up, and they cleared by 11:17.

**Next steps:**
1. Restart bgpd or FRR on ce04 by hand and find out why the restart script fails. Likely causes are a leftover pid file or socket, a config error, or a resource limit.
2. Check that the sessions to bb01 and bb02 come back and that the customer's routes are announced again.
3. Get the crash log or core dump to find out why it crashed.
4. Add a Zabbix trigger that fires when the BGP checks stop updating or bgpd isn't running.
