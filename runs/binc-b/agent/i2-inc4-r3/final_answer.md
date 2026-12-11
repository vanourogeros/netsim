<!-- cost_usd=0.17663210000000001 turns=11 duration_ms=26819 -->
The BGP daemon (bgpd) on ce04.custb crashed and won't restart, so the site's LAN routes are no longer advertised to the backbone. The access line itself is fine. The outage is still ongoing.

**What happened:**
- **11:28:51 UTC:** bgpd on ce04.custb died. zebra logged "Client 'bgp' encountered an error and is shutting down" and removed the BGP routes from the routing table.
- **Same moment:** bb01 and bb02 both logged peer 10.255.1.4 down with "Peer closed the session". That is what triggered the alarms.
- **11:28:56 and 11:29:57:** the FRR watchdog (watchfrr) tried to restart bgpd twice. Both attempts logged "Cannot stop bgpd: pid 35 not running" and then "Failed to start bgpd!".
- **Now (11:30:11):** querying the router directly returns "bgpd is not running".

**Why the line looks up:** the uplink to bb05 (eth1) is up with no errors or discards. The other routing protocols on that link (IS-IS and LDP) are still up, and the router answers ping. Only BGP is down.

**Monitoring gap:** the router's own BGP status in Zabbix stopped updating at 11:28:49 and still shows "established". It's stale, so don't rely on it.

**Background:** the routing software (FRR) on ce04 and ce05.custb was restarted together at 11:16. After that, ce04's session to bb02 dropped once at 11:17:15 and came back a second later.

**Next steps:**
1. Get console or management access to ce04 and find out why bgpd won't start: check the logs, any crash dump, a leftover pid file, the config, and memory and disk space.
2. Start bgpd by hand, or restart FRR. Then confirm the sessions to bb01 and bb02 come up and the LAN prefixes are advertised again.
3. If it keeps crashing, collect the crash data for an FRR bug report. Consider rolling back whatever changed at the 11:16 restart.
4. Check ce05.custb for the same problem, since it was restarted at the same time. It looks healthy right now.

The other open alarms in Zabbix are for other customers' routers and are unrelated to this ticket.
