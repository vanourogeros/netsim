<!-- cost_usd=0.21839210000000003 turns=17 duration_ms=38912 -->
ce03.custa is cut off because the MTU on bb06's port facing it (eth4) is set to 1400. NetBox says it should be 1600, and ce03's side (eth1) is still at 1600. The problem is still going on.

**What happened (all times UTC):**
- **11:20:56:** bb06 eth4 bounced and came back up with MTU 1400.
- **From about 11:20:59:** bb06 started discarding packets coming in from ce03. Traffic from ce03 fell from tens of Mb/s to about 600 bps.
- **11:21:04:** bb06 dropped its IS-IS adjacency to ce03 ("holding time expired"). ce03 pads its IS-IS hellos to 1600 bytes, so bb06 now throws them away.
- **11:21:12–15:** ce03 is no longer reachable over IS-IS, so its BGP sessions to bb01 and bb02 timed out. Those are the alarms on the ticket.

**Why ce03 doesn't fail over:** the break is one-way. ce03 still receives bb06's smaller hellos, so it thinks its IS-IS adjacency is up and its interface stays up.

**Still ongoing at 11:22:16:**
- bb06 keeps logging "no p2p neighbor on circuit eth4".
- Both BGP sessions are still down.
- bb06 eth4 is still discarding inbound packets.

**Evidence:**
- `show interfaces eth4 detail` on bb06 shows MTU 1400 and the 11:20:56 link-up.
- The same command for eth1 on ce03 shows MTU 1600.
- NetBox records 1600 on both ends.
- Zabbix discard and traffic history for bb06 eth4.
- IS-IS and BGP logs on ce03, bb06, bb01 and bb02.

**Recommended actions:**
1. Set bb06 eth4 back to MTU 1600. Then check that IS-IS comes up on both sides and that the BGP sessions to bb01 and bb02 are back.
2. Find out who changed the MTU around 11:20:56 and why, since no maintenance was known.
3. Add alarms for MTU that differs from NetBox and for IS-IS adjacencies that are up on only one side.

The other open alarms are older or belong to other customers and aren't related. Everything restarted around 11:16:30 and recovered by 11:17:04. ce01.custa and ce047.org029 each had a short outage between 11:17 and 11:21 and recovered.
