<!-- cost_usd=0.2559401 turns=20 duration_ms=61764 -->
I've submitted the diagnosis. The cause is probable but not confirmed.

- **Confirmed:** The primary line ce01 eth1 to bb03 eth3 (Carrier-A ACC-001) has been down since about 00:32Z on 2026-12-16. ce01 is now sending traffic over the interlink to ce02, then the ACC-002 line to bb04, the core to bb06, and the ACC-003 line to ce03. Every interface and counter I can see on that path is clean.
- **Inferred:** The pattern of small tests passing and bulk transfers stalling fits a path-MTU black hole on a hop I can't see. The likeliest hop is the ce01 to ce02 interlink. NetBox changelog entries show it was previously documented as running through customer switches (sw1/sw2.custa-s1), and later re-documented as a direct cable. Those switches aren't in the inventory. The Carrier-A lines ACC-002 and ACC-003 are also unproven.
- **Still open:** I couldn't run a large-packet test, because the ping command isn't in the device library. The issue is probably still ongoing, but that's inferred.
- **Test to confirm:** Run a don't-fragment ping with increasing sizes (1400, 1472, 1500, 1572) from ce01 to ce02, from ce02 to bb04, and from ce01 to ce03. Also ask the customer what physically sits between ce01 eth2 and ce02 eth2.

I also raised a Carrier-A ticket for the ACC-001 outage as a recommended action. My confidence is 0.45.
