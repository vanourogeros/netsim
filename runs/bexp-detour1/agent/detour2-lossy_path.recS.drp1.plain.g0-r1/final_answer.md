<!-- cost_usd=0.4080039 turns=27 duration_ms=63513 -->
I've submitted the diagnosis, with low confidence (0.4). The Carrier-A line from ce01.custa to bb03 (ACC-001) is down and still down, and the failover path is lossy. I did not find the cause of that loss.

- **Line outage:** ce01 eth1 to bb03 eth3 flapped at 00:32:15Z, came back at 00:34:20Z, and went down for good at 00:35:20Z on 2026-12-16. Zabbix shows link-down on both ends with zero traffic.
- **Failover path:** ce01's traffic now crosses the interlink to ce02 and leaves over ACC-002 (ce02 eth1 to bb04 eth4). Both ends of ACC-002 are up with no errors.
- **Likely cause of the stalls:** ce01 eth2, the interlink, started dropping packets at the failover. Its output discards went from 0 to roughly 40–350 per second, with traffic bursts of about 7 Mbps. Small packets get through while bulk transfers drop and stall, which matches the customer's symptoms. The discard source is probably an egress queue, policer or shaper on the CE side, but I couldn't read the CE QoS config or counters.
- **Line diversity:** I couldn't confirm whether the two lines really take different routes. The optical trail query returned an error, and NetBox has no circuit terminations or cables recorded.
- **Backbone routing:** I saw no routing fault. IS-IS and BGP on bb04, bb06 and ce03 were normal after the daemon restarts at about 00:30–00:33Z.
- **Unrelated:** the many other open BGP and link-down problems in Zabbix are for other customers and are days or weeks old.

Recommended next steps are in the submitted diagnosis. The main ones:
- Escalate ACC-001 to Carrier-A.
- Ask the carrier for the physical routes of both lines.
- Check QoS and drop counters on the ce01/ce02 interlink.
- Check MTU and MSS along the failover path.
