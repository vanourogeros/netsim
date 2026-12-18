<!-- cost_usd=0.32996650000000005 turns=29 duration_ms=58707 -->
I've submitted the diagnosis, but I only have a partial answer. I couldn't find the cause of the carrier outage or of the slow transfers.

- **What's down:** the Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) is down and still down at ticket time. It first dropped at about 00:32 UTC on 2026-12-16 and flapped at 00:34 and 00:35 before staying down.
- **Different routes:** the "different routes" belief isn't supported. NetBox lists all three custa lines (ACC-001, 002, 003) as Carrier-A circuits, so a shared carrier path is possible. The Ciena shelves show every port up and nothing for the bb03 line, so I found no optical fault.
- **Failover:** ce01 is failing over through the ce01–ce02 interlink and ce02's line to bb04. That path is lossy, with about 28–49 outbound discards per second on ce01 eth2. ce02 eth1 also receives only about 15 kbps while sending about 1.8 Mbps. That asymmetry could explain stalled large transfers while small tests pass, but I haven't proven it.
- **What I ruled out:** I found no interface errors on the bb03, bb04 or bb06 ports, and the MTUs are consistent (1600 on access and interlink ports, 9100 on core).
- **What I couldn't check:** the command library wouldn't let me read the routing table on ce01 or ce02, and I didn't trace the optical service end to end. I put confidence at 0.4.

**Recommended actions:**
1. Raise ACC-001 with Carrier-A and ask for the physical routes of all three lines.
2. Look into the discards on the interlink and the asymmetric traffic on ce02.
3. Check whether traffic can be steered over ce03 (ACC-003 via bb06), which has spare capacity.
