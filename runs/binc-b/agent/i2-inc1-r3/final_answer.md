<!-- cost_usd=0.27337100000000003 turns=17 duration_ms=34213 -->
ce03.custa's site is unreachable because the MTU on bb06 eth4 is wrong. That is our side of the access link to ce03, and the problem is still going on. I've submitted the diagnosis.

**Cause:** bb06 eth4 is running at MTU 1400. NetBox says it should be 1600, and ce03 eth1 on the other end is at 1600. ce03's IS-IS hellos (routing protocol keepalives) are padded to 1600 bytes, so bb06 drops them.

**Timeline (UTC):**
- **11:20:56:** bb06 eth4 bounced, which fits the MTU being changed then. No maintenance was recorded.
- **11:21:04:** bb06 lost its IS-IS adjacency to ce03 ("holding time expired"). Since then it has logged "no p2p neighbor on circuit eth4" about every 9 s.
- **11:21:12–15:** with no route to ce03's loopback, ce03's BGP sessions to the route reflectors bb01 and bb02 timed out on both sides. ce03 lost all its routes, so the customer site dropped off.

**Still ongoing:** as of 11:22:16 bb06 is still logging that message, ce03's BGP sessions to bb01/bb02 are stuck trying to reconnect, and the alarms are still open. The link shows up/up and ce03 still answers ping on its management address, so this is a routing outage, not a physical one.

**Actions:**
1. Set bb06 eth4 back to MTU 1600.
2. Check that IS-IS on eth4 and the ce03–bb01/bb02 BGP sessions come back up, and that the routes for the customer's networks behind ce03 are back in bb01/bb02.
3. Find out who or what changed bb06 eth4 at about 11:20:56 without a maintenance window.
4. Consider a check that compares live interface MTU with NetBox.

**Not related to this ticket:** there was a short flap on ce047.org029 (bb06 eth128) that recovered by 11:21:06. Zabbix also has a lot of old BGP-down and link-down alarms for other customers.
