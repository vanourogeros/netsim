<!-- cost_usd=0.5193032000000001 turns=32 duration_ms=73212 -->
The carrier access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) is down, and it was still down at 00:37 UTC. I don't have a confirmed reason why transfers are slow, only a strong lead.

- **The line:** it flapped before going down for good. IS-IS to bb03 dropped at 00:32:15, came back at 00:34:20, and dropped again at 00:35:20. Both ends show 0 bps with no errors or discards.
- **Not our transport:** the Ciena optical layer shows no alarms. All 6 shelves are discovered, and every client and OTU2 port is up. The fault looks like it is on the carrier line itself.
- **The failover:** it works in only one direction. ce02 now sends about 1.77 Mbps to bb04 for ce01's traffic. The return traffic into ce02 eth1 fell from about 4.4 Mbps to about 15 kbps. That fits "small tests work, bulk transfers stall".
- **Not confirmed:** I don't know why the return traffic is missing. It could be stale routes still pointing at bb03, or a shared bottleneck on the backup path.
- **The "different routes" belief:** I couldn't verify it. NetBox has no circuit terminations for ACC-001, ACC-002 or ACC-003, and the Ciena search returned no services for these circuits.

All the interfaces I checked have MTU 1600, so I saw no sign of an MTU problem.

I submitted the diagnosis with 0.55 confidence. The recommended next steps are:
- Escalate ACC-001 to Carrier-A, and ask for the physical routes of ACC-001 and ACC-002.
- Check where ce01's return traffic is being forwarded on ce01, ce02, bb02 and bb04.
- Run a bidirectional large-packet test between the two sites to confirm which direction loses traffic.

The Zabbix problem list has many unrelated BGP-down and link-down events on other customers' routers (ce006, ce087, ce188 and others). I left those out of this diagnosis.
