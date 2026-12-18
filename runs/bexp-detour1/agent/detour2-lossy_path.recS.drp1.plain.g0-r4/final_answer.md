<!-- cost_usd=0.3699275 turns=30 duration_ms=72451 -->
The ce01–bb03 carrier line (ACC-001, Carrier-A) is down and still down. The slow, stalling transfers are probably an MTU problem on the backup path through the customer's switches. I couldn't confirm that, so my confidence is about 50%.

- **The outage:** IS-IS between ce01 and bb03 dropped at 00:32:15Z, recovered at 00:34:20Z, and dropped again at 00:35:20Z. The Zabbix link-down triggers on bb03 eth3 and ce01 eth1 are still open. The whole backbone restarted FRR at 00:30:54Z, just before the flapping began.
- **Failover:** it worked. ce01 now reaches site 2 (172.20.2.0/24) through ce02 over the eth2 interlink, and ce02 uses its own line to bb04 (ACC-002). I saw no errors or discards on bb04 or bb06.
- **Likely cause of the slowness:** the interlink runs through the customer switches sw1.custa-s1 and sw2.custa-s1. Those ports have no MTU recorded in NetBox, while the CE routers use 1600. MPLS-labelled frames are larger than 1500, so a switch limited to 1500 would drop large packets and pass small ones.
- **Two things I couldn't check:** the router command library has no ping, so I couldn't send a large DF-bit test. The Ciena optical controller had no records for these services, so I couldn't rule out a shared fibre route between the two lines.
- **Documentation gap:** the interlink cables and switches were only added to NetBox on 2026-12-18, so the backup path wasn't documented when the line failed.

I submitted the diagnosis with these actions:
1. Open a fault with Carrier-A on ACC-001 and ask whether its route is shared with ACC-002.
2. Check the MTU on the sw1 and sw2 interlink ports and set it to at least 1600.
3. Test with large DF-bit pings across the interlink once a ping command is available.
4. Re-run the customer's large transfer after the fix.
5. Update NetBox with the real topology and the carrier route diversity.

Several unrelated long-standing Zabbix problems on other CE routers and backbone links also show up. They aren't part of this ticket.
