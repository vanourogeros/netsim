<!-- cost_usd=0.16115589999999996 turns=24 duration_ms=40134 -->
ce03.custa's site is still down. I believe the cause is an MTU mismatch on its access line ACC-003 (ce03 eth1 ↔ bb06 eth4); this is likely, not proven.

**What I found**
- **The mismatch:** on the live router, bb06 eth4 has an MTU of 1400. ce03 eth1 has 1600, and NetBox also records 1600 for bb06 eth4. So the live setting on bb06 doesn't match what's documented.
- **Timeline:**
  - 11:16:31 UTC: bb06 eth4 went down.
  - 11:16:34: BGP alarms fired on ce03 and bb06.
  - 11:17:04: those alarms cleared.
  - 11:20:56: bb06 eth4 came back up (its last link-up).
  - About 11:21:11: ce03 dropped both BGP sessions to the route reflectors bb01 and bb02 with "Hold Timer Expired".
  - 11:21:14: the alarms re-opened. They are still open, and both sessions are stuck trying to reconnect.
- **The basics are fine:** the link, IS‑IS, LDP and ping are all up, and ce03 has routes to bb01 and bb02. Only BGP fails, the same way to both route reflectors. bb06's own sessions to them are fine, so the problem is on the bb06–ce03 link, not in the core.
- **How it fails:** my best explanation is that large packets coming down to ce03 are dropped at bb06 eth4. ce03 then stops hearing from the route reflectors until its hold timer runs out.
- **Customer impact:** ce03 has 0 prefixes from the route reflectors, and its customer LAN port (eth2) is sending nothing, so the site can't be reached.
- **Probable cause of the change:** the link flaps and the 1400 value suggest someone changed bb06 eth4 at about 11:16–11:21. There was no maintenance and nothing in NetBox.

**Recommended actions**
1. Set bb06 eth4 MTU back to 1600.
2. Confirm both sessions to bb01 and bb02 come up and the customer LAN 172.20.2.0/24 is reachable again.
3. Check bb06's change history to see who made the change.
4. Check other bb06 access ports for the same problem.

**Other findings**
- The log store isn't working (its tables can't be found), so I couldn't check syslog.
- ce03 reports an unusually small TCP segment size (MSS 524) on its BGP sessions.
