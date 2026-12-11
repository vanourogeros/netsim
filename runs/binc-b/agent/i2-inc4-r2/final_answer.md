<!-- cost_usd=0.11786769999999999 turns=13 duration_ms=29208 -->
The customer site is unreachable because BGP on ce04.custb crashed at 11:28:51Z and won't restart. It is still down now (11:30Z). The access line, IS-IS, LDP and ping are all fine; only BGP is broken.

**Evidence**
- **ce04's own logs:** at 11:28:51 the FRR watchdog logged "bgpd state -> down : read returned EOF", and 4 BGP routes were removed from the routing table.
- **Restart attempts:** the watchdog tried to restart BGP at 11:28:56 and again at 11:29:57. Both failed with "Cannot stop bgpd: pid 35 not running" and "Failed to start bgpd!".
- **Backbone side:** bb01 and bb02 both logged "Peer closed the session" at 11:28:51. On bb01 right now, the session to ce04 (10.255.1.4) is "Active", not up, and it has 0 prefixes from ce04.
- **Line looks healthy:** eth1 towards bb05 is up with no errors, IS-IS has 1 adjacency, LDP has 1 session and ping answers. That's why the customer says the line looks up.
- **No open alarm:** Zabbix still shows ce04's BGP sessions as up because that data stopped updating at 11:28:49, two seconds before the crash. So there is no open problem in Zabbix even though BGP is down.

**Next steps for whoever is on duty**
1. On ce04.custb, find out why BGP won't start: check the FRR logs, look for a crash dump, check the BGP config, disk and memory, and look for a leftover process-ID file.
2. Fix the cause, restart BGP, and check that sessions to bb01/bb02 come up and the customer's routes are advertised again.
3. Add an alarm for when the BGP status data stops updating, so a crash like this isn't hidden again.
4. If it looks like a software bug, raise it with the vendor (FRRouting 10.5.0_git).

**Not the cause of this ticket**
- Around 11:16–11:17Z both ce04 and ce05 had a short BGP drop that looked like a restart, and it recovered by itself.
- ce05.custb is healthy now: its session with bb01 has been up for about 13 minutes.
- A different customer router, ce047.org029, had a short drop via bb06 at 11:19–11:21Z and recovered.
