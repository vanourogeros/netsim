<!-- cost_usd=0.34496699999999997 turns=22 duration_ms=48438 -->
The cause is packet loss on the backbone link from bb02 to bb03 (bb02 eth2), and it is still going on. I've submitted the diagnosis.

**What the data shows**
- **When it started:** outbound discards on bb02 eth2 went from 0 to non-zero at about 11:26:05–11:26:09 UTC. The rate went to about 250 packets/s, dropped back to 1–12/s, then rose again to 53/s and 222/s in the last two samples (11:27:29 and 11:27:34).
- **Not congestion:** earlier in the same window this link sent 20–36 Mbps with no drops. Now it drops about 250 packets/s at only about 8 Mbps. That looks like a fault on the link or a wrong queue or rate-limit setting, not a full link.
- **Only this link:** every other backbone interface, and the far end on bb03, shows 0 discards and 0 errors. bb02 eth2 itself is up at 10G with no errors. There is no log message at 11:26.
- **Why no alarm:** we have no trigger on discard rate, so nothing opened. That matches "no alarms are open" in the ticket.
- **Who is hit:** customer B's site ce05 is on bb02 and customer A's site ce01 is on bb03. Their traffic crosses this link. Each customer's other sites may also be affected, depending on routing. All their CPE routers still answer ping, so this is loss, not an outage.

**What I couldn't confirm:** I couldn't see the mechanism on bb02. The class-of-service command timed out and the queue and rate-limit commands aren't supported on this router. I'd put confidence at about 0.7.

**Recommended next steps**
1. Check bb02 eth2 for any egress queue, rate limit, shaper or test-impairment setting added around 11:26, and look at change and automation logs for bb02 at that time.
2. Until it's fixed, raise the IS-IS metric on the bb02–bb03 link or drain it, so customer traffic takes another route (for example bb02→bb01→bb06→bb04).
3. If no config change explains it, check the optics and cabling on bb02 eth2 and bb03 eth1.
4. Add a Zabbix trigger on outbound discards for core links so this kind of loss raises an alarm.

Several other things showed up but don't explain this ticket: old open alarms on other customers' CPE routers, and link and BGP flaps between 11:16 and 11:22 that all recovered before the loss began.
