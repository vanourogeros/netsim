<!-- cost_usd=0.3134577 turns=24 duration_ms=44845 -->
I've submitted the diagnosis. The slowdowns come from packets being dropped as they leave bb02 on eth2, the core link from bb02 to bb03. It was still happening when the clock froze, and no alarm covers it.

- **Since when:** the drops started at about 11:26:09 UTC, roughly 80 s before the ticket opened. Before that the counter was 0 on every sample.
- **How bad:** about 1–12 dropped packets per second when quiet, and about 170–250 per second during transfer bursts. The last sample, at 11:27:34, was 222/s. Losing packets under load makes TCP slow down and retry, which matches "slow and stalling transfers".
- **Not congestion:** only about 1–8 Mbit/s goes out on a 10G link. There are no interface errors, the link is up, and routing (IS-IS and BGP) is stable. That points to a rate limit, shaper or deliberately added packet loss on that interface. I couldn't confirm which: the queue/shaping command on bb02 timed out, and the interface output showed nothing unusual.
- **Only here:** no other backbone or customer router interface is dropping packets. Traffic in the other direction, bb03 to bb02, runs up to about 21 Mbit/s with no loss. I didn't confirm which two customers are affected. It is most likely flows crossing bb02→bb03, probably custA (ce01.custa sits on bb03) and custB.
- **Why no alarm:** there is no Zabbix trigger for packet discards.

**Next steps:**
1. On bb02, check the eth2 outbound queue, shaping and policing settings and remove any unintended limit or loss.
2. Check the bb02 change history.
3. As a stopgap, raise the IS-IS metric on bb02 eth2 so traffic avoids that link.
4. Add a discards trigger in Zabbix.
5. Confirm with the customers once the drop counter is back to 0.

**Other findings (not the cause):**
- ce03.custa's link to bb06 went down and came back between 11:21 and 11:22:43, and its BGP sessions recovered.
- The open Zabbix alarms on other customer routers are old and unrelated.
