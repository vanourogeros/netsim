<!-- cost_usd=0.18583300000000003 turns=13 duration_ms=27782 -->
The ticket is diagnosed and the diagnosis is submitted. The problem is still going on: the BGP process (bgpd) on the customer router ce04.custb has stopped and will not restart.

- **When:** At 11:28:51Z, ce04.custb logged that bgpd had disconnected ("read returned EOF"). The router dropped its 4 BGP routes, and bb01 and bb02 both reported that ce04 closed the session (10.255.1.4).
- **Why it hasn't recovered:** The router's process supervisor (watchfrr) tried to restart bgpd at 11:28:56 and 11:29:57. Both attempts logged "Failed to start bgpd!".
- **Current state (11:30:11Z):** On ce04.custb, the command `show bgp neighbor` returns "bgpd is not running". bb01 shows the session to ce04 as Active, meaning it is not established.
- **Why the line looks up:** The access link to bb05 (eth1) is up with no errors, and IS-IS, LDP and ping all work. With BGP down, the site's routes aren't advertised, so the customer can't be reached.
- **Misleading monitoring:** Zabbix still shows ce04's BGP peers as established (value 6). Those items stopped updating at 11:28:49 and are just keeping their last value.

**Next steps:**
1. Find out why bgpd won't start on ce04.custb. Check the crash dump or logs, the configuration, any leftover pid or lock file, and memory and disk.
2. Once fixed, restart bgpd (or the whole routing service) manually, then confirm the sessions to bb01 and bb02 come back up and the customer's routes reappear.
3. If it keeps failing, escalate with the crash details. In the meantime, check whether the customer's other router, ce05.custb, can carry the site's traffic.
4. Change the BGP state items in Zabbix so they show "no data" when bgpd is down, instead of the last value.

I also saw a few things unrelated to this ticket. ce04 had a short timeout on its BGP session with bb02 at 11:17 that recovered within a second. ce03.custa had a similar drop at 11:21 and was back by 11:22. On bb03, the port facing ce01.custa (eth3) went down at 11:17:51. There are also many old open alarms for other customers' routers.
