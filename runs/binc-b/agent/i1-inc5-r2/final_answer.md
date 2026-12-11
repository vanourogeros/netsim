<!-- cost_usd=0.2328555 turns=13 duration_ms=31903 -->
bb05 restarted unexpectedly at about 11:31:27 UTC and was back up roughly 75 seconds later. Everything has recovered and nothing is still broken, but we don't know yet why it restarted.

**Impact**
- ce04.custb has only one access link, to bb05, so it was completely cut off from about 11:31:27 to 11:32:40.
- The core briefly lost its links to bb05: bb04 eth2 and bb06 eth1 went down, and the BGP sessions from bb01 and bb02 to bb05 dropped.

**Evidence that it was a restart, not a link fault**
- At 11:31:26, every neighbour of bb05 (bb04, bb06 and ce04.custb) lost its IS-IS adjacency at the same moment.
- bb01 and bb02 both saw the bb05 BGP session closed from bb05's side.
- bb05 itself logged nothing beforehand: no shutdown, crash or config messages.
- It came back at 11:32:01 as a fresh start, with all its routing daemons starting from scratch. Its uptime counter showed 61 s at 11:33.

**Current state:** bb05 answers ping. All 3 interfaces, the IS-IS adjacencies, the LDP sessions and both BGP sessions are up. ce04.custb's BGP was back by 11:32:38, and no alarms are open for bb05 or ce04.custb.

**To do**
- Find out why bb05 restarted. Check the host or hypervisor logs for crashes or memory kills, and ask whether anyone restarted it by hand.
- Keep an eye on bb05 for another restart, since it has only been up about a minute.
- Tell custb about the outage. Consider giving ce04.custb a second access link so one router can't cut it off.

**Separate issues worth their own tickets**
- **ce04.custb BGP crash:** its BGP process crashed at 11:28:51. The automatic restart failed twice and only worked at 11:30:26, about 1.5 minutes before bb05 went down.
- **Unrelated events:** ce03.custa's BGP sessions dropped from 11:21 to 11:22, and the link between bb03 and ce01.custa went down from 11:17:54 to 11:19:59.
- **Not faults:** the large BGP alarm burst at 11:16:34 was the whole network starting up. The old open alarms on the orgXXX customer routers have nothing to do with this ticket.
