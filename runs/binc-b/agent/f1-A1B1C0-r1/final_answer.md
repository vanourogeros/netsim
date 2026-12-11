<!-- cost_usd=0.342094 turns=25 duration_ms=50432 -->
The most likely cause is a fault on the Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3). It went down at about 11:17:51 UTC and was still down when I picked up the ticket. bb03 logged "Network is down" on eth3, and the IS-IS adjacency between bb03 and ce01 dropped on both ends at the same moment. Zabbix link-down events on both ends were still unresolved.

I couldn't confirm why traffic is only partly passing. ce01 now reaches the backbone only through ce02 over the ce01–ce02 interlink. That interlink is showing outbound discards on ce01 eth2. ce02 and ce03 receive about 1.4–2.2 Mbps on their carrier lines but send only about 50–76 kbps. That pattern fits a partial blackhole or an overloaded surviving path.

I also couldn't verify that the lines really take different routes. The Ciena inventory has no records for the access lines, and the NetBox circuit terminations are empty. A different customer's link on bb06 (eth128, ce047.org029) dropped at 11:19:13. bb06 is the carrier end of ce03's line (ACC-003), so there may be a wider Carrier-A disturbance. That is only a hypothesis. I ran no live commands on the routers.

I submitted the diagnosis with confidence 0.5. The recommended actions are:
- Escalate ACC-001 to Carrier-A, and ask for the physical routes of ACC-001/002/003 and whether the bb06 drop is related.
- Check light levels and Ciena alarms on the ce01 eth1 and bb03 eth3 ends.
- Trace the site-to-site path and check the interlink discards on ce01, ce02 and ce03.
- Consider shifting traffic onto the healthy ce02 and ce03 lines.
- Fix the missing carrier-path data in NetBox.
