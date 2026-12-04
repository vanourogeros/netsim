<!-- cost_usd=1.6027407 turns=75 duration_ms=170865 -->
I've submitted the diagnosis: large packets arriving at **aaa-1's WAN interface (eth2)** are being silently dropped, and this was **still happening** at 14:40:29Z. My confidence is 0.87.

**Who is affected:** users sending bulk data to site aaa (172.16.2.0/24). Pings, tunnel monitoring, OSPF and TCP handshakes still get through, so everything looks healthy and other destinations work normally.

**Since when:** between about 14:38:30 and 14:38:55Z.

**Evidence**
- **Drops:** `rx_dropped` on aaa-1 eth2 was zero before the 14:38:57 poll and has recurred in most polls since. It reached 1779 and 1246 while bax-1 was sending 1476-byte UDP packets to aaa, and that traffic never showed up on aaa's LAN.
- **Stalled transfers:** TCP transfers from bad and bau into aaa show no data after the first sampled full-size packet.
- **Packet size:** some traffic leaving aaa shrank from 1476 to about 1376 bytes. This suggests an effective WAN MTU of about 1400, while NetBox records 1500.

**Not confirmed:** I couldn't read the live MTU, so 1400 is inferred. I also can't tell whether the fault is the eth2 setting or the ISP hand-off on LINE-0031, and I found no log of a change.

**Next steps**
1. Check the running MTU on aaa-1 eth2 and its GRE interfaces, and restore 1500 / 1476 if they differ.
2. If eth2 already shows 1500, test from peer sites with don't-fragment pings and escalate to the ISP.
3. If a quick fix isn't possible, consider failing over to aaa-2, after checking its WAN MTU and tunnels first.
4. Confirm that `rx_dropped` stops rising and that bulk transfers to 172.16.2.10 complete.

**Separate issues to follow up:** several tunnels, mostly involving standby gateways, are down or flapping. The secondary tunnels from both hq gateways to aac-1 are also down, and eue-1 has an open ISP outage. I haven't linked any of these to this ticket.
