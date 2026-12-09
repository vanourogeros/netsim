<!-- cost_usd=0.7318034999999998 turns=43 duration_ms=74608 -->
I've submitted the diagnosis. I found the line fault but not what causes the partial traffic loss. The confirmed fault is ACC-001, the Carrier-A access line ce01.custa:eth1 to bb14:eth3. It went down at 19:00:15Z and was still down at 19:02:15Z. IS-IS dropped on both ends within about 25 ms, which points to a carrier or line problem rather than a ce01 config change. No alert fired for it.

**Failover:** ce01 now sends everything over the ce01–ce02 interlink to ce02 and out via bb21. Flow records show traffic between site 1 and ce03 (site 2) crossing in both directions, and I saw no interface errors or other adjacency changes.

**Not explained:** I couldn't find the "much traffic does not pass" symptom in the telemetry. Possible causes, none confirmed:
- **Shared route:** The two lines may not be as diverse as believed. Both paths toward ce03 go through the bb09/bb20 area.
- **Interlink load:** The interlink now carries all site 1 traffic. ce01 eth2 shows small bursts of tx drops and backlog.
- **MTU:** Hello padding is disabled on the interlink at both ends, which can hide an MTU problem.
- **LDP:** ce01 reports 0 LDP sessions, and the ce01–ce02 LDP session was only about 4 s old.

I couldn't run ping or traceroute, so I couldn't test the path directly. Confidence is about 0.4.

**Next steps:**
- Escalate ACC-001 to Carrier-A.
- Ask Carrier-A whether ACC-001 and ACC-002 share a duct or node.
- Run MTU-sized, DF-set pings and traceroutes from ce01 and ce02 to 172.20.2.10.
- Check the interlink for drops and LDP flapping.
- Retest once ACC-001 is back.
