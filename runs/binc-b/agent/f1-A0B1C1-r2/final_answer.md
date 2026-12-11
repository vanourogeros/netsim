<!-- cost_usd=0.4199364 turns=42 duration_ms=70380 -->
I submitted the diagnosis. I found the line failure but not the cause of the customer's partial loss, so confidence is low (0.4).

- **Line failure:** Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at 11:17:51 UTC and is still down. bb03 reported "Network is down" at the same instant, so it looks like loss of carrier on the line. I could not see the carrier-side cause.
- **Failover works at the routing level:** ce01 now reaches ce03 through ce02 and the second line (ce02 to bb04). bb04 then load-balances toward ce03 over two paths, via bb05 and via bb06.
- **No MTU fault found:** I checked live MTU on every hop and it matches the documented values. The access links and the ce01–ce02 link are 1600, and the core links are 9100. The optical services on the core links show as up. So the work-note suspicion is not confirmed. I did not run a large-packet ping, because no ping command was available in the device library.
- **Possible cause of the partial loss:** Both lines are Carrier-A circuits, and neither NetBox nor the optical controller records their physical routes. They may not be diverse, but I could not prove it.
- **Other things I noticed:** All devices flapped links and restarted BGP and IS-IS at about 11:16:30–11:17:05, shortly before the line failure. Several unrelated BGP and link-down problems are open for other customers, one of them (ce047.org029) at about 11:19.

Recommended next steps:
- Open a fault with Carrier-A on ACC-001 and ask for the physical routes of both lines.
- Finish the large-packet test with a don't-fragment ping from ce01 and ce02 to ce03, including each leg of the bb04 load-balancing.
- Find out what caused the 11:16:30 restart.
