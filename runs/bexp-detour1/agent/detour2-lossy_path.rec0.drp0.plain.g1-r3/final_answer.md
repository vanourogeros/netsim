<!-- cost_usd=0.1983995 turns=16 duration_ms=39968 -->
I've submitted the diagnosis. The cause of the slow, stalling transfers is not confirmed, and my confidence is about 0.5.

**Confirmed**
- **Carrier line down:** ce01's access line to bb03 (Carrier-A ACC-001) went down at about 00:32:15 on 2026-12-16 and has been flapping. IS-IS came back at 00:34:20 and dropped again at 00:35:20. Zabbix shows the line still down at the last poll.
- **Failover path:** ce01's BGP sessions to bb01 and bb02 dropped, then re-established at about 00:33. ce01 now appears to rely on its interlink to ce02 and ce02's access line to bb04 (ACC-002).
- **Our side looks clean:** ce02 eth1 and bb04 eth4 both show MTU 1600 and link up. I found no errors or discards on ce01.

**Inferred**
- **Likely cause:** small tests pass while bulk transfers stall. That fits a path-MTU black hole, or loss under load, somewhere on the failover path I can't see. The Carrier-A circuit ACC-002 is the main suspect.
- **Shared path:** both access lines are Carrier-A circuits, so the "different routes" assumption is unproven.
- **Not measured:** I did not measure path MTU or loss end to end.

**Next steps**
1. Run DF-bit ping size sweeps from ce01 to ce02, then bb04, then ce03.
2. Raise ACC-001 and ask Carrier-A whether it shares a path or equipment with ACC-002.
3. Check the carrier handoff MTU on ACC-002.
4. As a stopgap, lower the MTU and clamp TCP MSS.

Unrelated: many other CE BGP sessions and access links have older open problems in Zabbix. All FRR daemons on ce01, ce02, bb03, bb05 and bb06 also restarted at 00:30:54, just before the outage.
