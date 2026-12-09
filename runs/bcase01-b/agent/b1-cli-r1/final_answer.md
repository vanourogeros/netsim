<!-- cost_usd=0.35907900000000004 turns=31 duration_ms=49419 -->
I've submitted the diagnosis. The problem is still ongoing, and my confidence in the full cause is about 0.6.

- **Trigger:** ce01.custa's access link to bb03 (ce01 eth1 to bb03 eth3) went down at about 17:44:30 UTC and is still down.
- **Failover:** Routing has reconverged. ce01's traffic now goes over the ce01–ce02 interlink (metric 500, via sw1/sw2) and then ce02's link to bb04.
- **Why traffic is partly lost:** The interlink shows tx drops and backlog under load. Small packets get through, but bulk transfers between the two sites are partly lost.
- **Not confirmed:** I did not find out why the carrier link dropped. I also could not test large packets across the interlink, so a switch MTU or policing limit there is only a hypothesis.
- **Diversity:** Both of the customer's lines land in pop02 (bb03 and bb04), so the lines are not as diverse as the customer believed.
- **Alerting:** The alert list for the last 24 hours is empty, so monitoring may not be alerting on this link-down.

Next steps:
1. Open a carrier ticket for the ce01–bb03 circuit.
2. Test large packets across the interlink and check sw1/sw2 for MTU, policing or port errors.
3. Re-enable IS-IS hello padding on the interlink so an MTU problem shows up as an adjacency failure.
