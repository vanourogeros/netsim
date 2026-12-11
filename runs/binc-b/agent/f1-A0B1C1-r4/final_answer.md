<!-- cost_usd=0.5220947999999999 turns=50 duration_ms=78972 -->
I've submitted the diagnosis, but I could only half-explain the ticket. My confidence is low (0.35).

- **Line outage:** ce01.custa's access line to bb03 (ACC-001, ce01 eth1 to bb03 eth3) went down at about 11:17:54 UTC and is still down. ce01 now reaches the other site only through its interlink to ce02, then bb04. From bb04 there are two equal-cost routes to ce03, via bb05 and via bb06.
- **MTU theory not supported:** The live MTUs on every hop I checked match the design, so the engineer's MTU suspicion has no backing. The access ports and interlink are 1600, the core links are 9100, and only the client ports are 1500, as intended.
- **Optical layer:** The Ciena optical controller shows all its ports and services up, so I found no optical fault.
- **Ongoing loss:** ce01's interlink port (eth2) has been discarding outbound packets since the failover, 0.2 to 6 per second right up to now. I suspect congestion or queue drops on the interlink, but that is a hypothesis I couldn't confirm.
- **What I couldn't check:** The device library has no ping command, so I couldn't test with sized packets. The Ciena service trail returned an error. The router logs only cover 11:16 to 11:19, which is too short to show why the line dropped.

Next steps for whoever picks this up:
1. Raise the ACC-001 outage with Carrier-A and ask whether the two lines really take different routes.
2. Run a sized-packet test between the sites over each of the two bb04 routes.
3. Check queue and drop counters on ce01 eth2 and the ce02 ports.
4. Don't change any MTUs until a sized test shows a problem.
5. Keep the ticket open until ACC-001 is restored.
