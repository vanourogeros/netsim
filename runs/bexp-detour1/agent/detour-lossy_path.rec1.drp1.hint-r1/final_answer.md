<!-- cost_usd=0.5192153 turns=45 duration_ms=75641 -->
I've submitted the diagnosis, but my confidence is low (0.4). I found the trigger and a likely weak spot, but I didn't measure the packet loss on any device.

- **Trigger:** The primary access line ce01.custa eth1 to bb03 eth3 went down at 00:32:15Z. It came back briefly (IS-IS up at 00:34:20) and dropped again at 00:35:20, so it is flapping. It is still down at 00:37.
- **Failover path:** Traffic now runs ce01 → ce02 → bb04 → bb05 or bb06 → ce03. The routes on ce01, ce02 and bb04 confirm this. bb04 splits traffic equally between its two uplinks, eth2 to bb05 and eth3 to bb06.
- **Likely cause of the loss:** In the optical inventory, both bb04 uplinks end on the same pair of Ciena shelves, AAM7-6500-B and EAP7-6500-B. So the two "different" routes share one optical span. A lossy span would hit every failover flow whichever uplink it takes. That would explain about one ping in six lost at every packet size, and why bulk transfers stall while small tests mostly work.
- **What is missing:** Interface errors and discards are clean, and the optical layer shows every port up with no alarms. The optical tools showed no signal-quality data. The router commands gave no packet counters, and ping isn't in the command library.

Next steps for the team:
- Check bit-error and signal-power readings on the AAM7↔EAP7 line ports.
- Force traffic onto one uplink at a time, for example by raising the IS-IS metric on one of them, to find which is lossy.
- Find out why the ce01–bb03 line is down and flapping, and restore it.
- Record the shared span in NetBox, since the two customer lines are not actually diverse.
