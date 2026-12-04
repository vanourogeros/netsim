<!-- cost_usd=0.7628689 turns=35 duration_ms=64370 -->
## Ticket: file transfers to site aaa hang

**Still ongoing** at 14:40:29 UTC. aaa-1 was still dropping inbound packets in the latest samples.

**Cause:** aaa-1, the active gateway at aaa, is dropping full-size packets arriving on its WAN port (eth2, LINE-0031). The most likely reason is an MTU below the intended 1500 on that port or the ISP hand-off. I couldn't read the running MTU, so that part is inferred. My confidence in the diagnosis is about 0.88.

**Evidence**
- **Matching counts:** during a UDP transfer from bax-1 to aaa, aaa-1 eth2 logged 1779 and then 1246 `rx_dropped`. This matches the excess packet rate bax-1 was sending, and the data never reached the aaa LAN.
- **Direction:** uploads from aaa reached about 21 Mbps. Traffic from aaa-1 to its LAN never exceeded about 0.6 Mbps in the three minutes of counters.
- **Packet size:** pings and TCP ACKs get through. A 1476-byte inner packet plus 24 bytes of GRE needs the full 1500.
- **Onset:** the first drops are in the 14:38:57 sample. Counters only start at 14:37:47, after service restarts on aaa-1, so it could have begun earlier.

**What to do**
1. Run `ip -d link show eth2` on aaa-1. If the MTU is below 1500, restore it, make it persistent and find out what changed it.
2. If it reads 1500, send don't-fragment pings of increasing size to 198.18.3.2 and take the result to the ISP.
3. As a workaround, you could fail over to aaa-2. First confirm that 1500-byte packets reach 198.18.4.2; it has carried no bulk traffic, so its clean counters prove nothing.
4. Confirm the fix with a download into aaa and check that `rx_dropped` stops rising.

**Separate follow-up:** there are open tunnel-down alerts toward bag-2 and baj-2, more on the HQ and aab tunnels, and an ISP outage on eue-1. I found nothing linking them to this ticket.

I've submitted the diagnosis.
