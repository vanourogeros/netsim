<!-- cost_usd=0.1119446 turns=14 duration_ms=29124 -->
The customer site is down because the BGP process (bgpd) on ce04.custb crashed at 11:28:51Z and won't restart. The access line is fine; this is still ongoing.

**Evidence:**
- **On ce04:** watchfrr logged "bgpd state -> down : read returned EOF", and the CE dropped its 4 BGP routes.
- **On bb01 and bb02:** both logged at the same moment that ce04 (10.255.1.4) closed the session.
- **Restarts fail:** watchfrr tried at 11:28:56 and 11:29:57, and both times logged "Failed to start bgpd!".
- **Live check:** at 11:30:11, ce04 replies "bgpd is not running", and bb01 shows the session to ce04 in state Active (not connected).
- **The line is healthy:** eth1 to bb05 is up with no errors, IS-IS and LDP are up, and the router answers ping. That's why "the access line looks up."
- **LAN side:** outbound traffic on eth2 has dropped to 0.

**Monitoring gap:** Zabbix still shows both BGP sessions as up. Those values stopped updating at 11:28:49, just before the crash, so this outage has no open alarm. The BGP alarms the ticket mentions are from an earlier event (below), and they cleared within 30 s.

**Next steps:**
1. On ce04, find out why bgpd won't start: check the FRR logs, any core dump, the config, leftover pid/socket files, and memory and disk.
2. Restart bgpd or the whole FRR service. If it keeps crashing, escalate to the FRR vendor with the core dump.
3. Once it's back, check the sessions to bb01 and bb02 come up and the customer's routes are advertised, then confirm with the customer.
4. Change monitoring so a stale BGP state value, or bgpd being down, raises an alarm.

**Unrelated:**
- ce04 and ce05 both restarted at about 11:16 and recovered. That restart caused the earlier BGP alarms.
- ce047.org029 had a brief, unrelated flap via bb06 at 11:19–11:21 and recovered.
