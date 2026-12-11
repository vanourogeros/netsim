<!-- cost_usd=0.2465332 turns=20 duration_ms=36956 -->
ce03.custa's site is down because the MTU on bb06 eth4, its access port toward ce03, is set to 1400. NetBox and the CE side (ce03 eth1) both have 1600. The outage is still going on now.

**What happened:**
1. **11:20:56:** bb06 eth4 went down and came back up, which is most likely when the MTU changed. NetBox has no record of the change.
2. **11:21:04:** bb06 dropped the IS-IS adjacency to ce03 ("holding time expired"). ce03 pads its hellos to 1600 bytes, so bb06 throws them away: Zabbix shows about 0.5 inbound discards per second on bb06 eth4.
3. **11:21:12–15:** With IS-IS gone, ce03 can't reach the loopbacks of bb01 and bb02. Both BGP sessions closed on hold-timer expiry, the customer's routes were withdrawn, and the site became unreachable.

**Why it's still ongoing:** both BGP alarms are still open. bb06 keeps logging "no p2p neighbor on circuit eth4" up to 11:22:15. The link is up with no errors and ping to ce03 works, because small packets still get through.

**What to do:**
- Set the MTU on bb06 eth4 back to 1600.
- Check that IS-IS on eth4 and both BGP sessions come back up.
- Find out who changed the MTU without recording it in NetBox, and check bb06's other interfaces for the same kind of change.

**Other things I saw:**
- Every router restarted at about 11:16:30. ce03's BGP sessions came back normally at 11:17:03, so this outage really started at about 11:21.
- Zabbix still shows 1 IS-IS adjacency on ce03 even though bb06 has dropped its side, so don't read that as healthy.
- The command `show isis interface eth4` on bb06 timed out.
- Short, unrelated flaps that have already recovered: ce047.org029 on bb06 eth128, ce01.custa on bb03 eth3, and ce04.custb's BGP session to bb02.
