<!-- cost_usd=0.4427339 turns=24 duration_ms=55189 -->
The slow transfers are caused by packets being dropped as they leave bb02 on eth2, the core link to bb03. It started at about **11:26 UTC** and is **still happening**.

**Why I think so**
- **When it started:** bb02 eth2 had no outbound discards until 11:26:04. From 11:26:09 it has dropped packets in bursts of up to ~249 per second, and the last sample (11:27:34) showed ~222 per second.
- **Effect on traffic:** before 11:26, transfers over this link ran at a steady ~20–22 Mbps. Since then they only manage short bursts that collapse, which matches "slow and stalling".
- **Not congestion:** the link is 10G and was sending only about 1 Mbps when the drops happened.
- **The link itself is fine:** no errors on either end, the link is up, and bb03 receives everything bb02 actually sends. So the packets are lost inside bb02 before they go out, most likely an egress shaper, policer or queue setting on that port.
- **Both customers use this link:** custb (ce05) connects to bb02 and custa (ce01) to bb03, so traffic between their sites crosses it.
- **Why no alarm:** there is no trigger on discards, and IS-IS and BGP stayed up.

I could not see the queue setup on bb02 eth2 directly: the class-of-service command timed out and the interface output doesn't show it. Logs and NetBox don't record who or what changed bb02 at 11:26.

**What to do next**
1. Check the egress queue settings on bb02 eth2 (e.g. `tc -s qdisc show dev eth2`) and remove whatever was added around 11:26.
2. If it can't be fixed quickly, raise the IS-IS metric on the bb02–bb03 link so traffic goes via bb01 and bb06 instead.
3. Confirm the discards go back to 0 and that custa and custb transfers are back to normal speed.
4. Find out who or what changed bb02 at 11:26.
5. Add Zabbix triggers for discards and errors on core links so this raises an alarm next time.

**Not related to this ticket**
- ce03.custa's link to bb06 flapped from 11:21 to 11:22. It has recovered, but check it if custa reports short outages.
- ce047 and ce236 had brief access flaps that also recovered.
- The many open CE BGP and access-link alarms are long-standing.
