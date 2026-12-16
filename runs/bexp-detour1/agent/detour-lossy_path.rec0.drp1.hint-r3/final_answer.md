<!-- cost_usd=0.2999472 turns=21 duration_ms=48314 -->
The ce01–bb03 carrier line is down. Failover works, but ce01 drops about 15% of packets on the way to ce02, so it is still degraded. I'm only moderately confident (0.55) in the cause of the drops, because I couldn't confirm what is dropping them on the device.

- **Carrier line:** ce01 eth1 and bb03 eth3 went down at about 00:32:15 and came back at about 00:34:20. They went down again at 00:35:20 and are still down. The IS-IS adjacency between ce01 and bb03 dropped each time, and the BGP sessions from ce01 to bb01 and bb02 reset at about 00:32:21–27 and re-established by about 00:33:28.
- **Failover loss:** ce01 now sends everything over its interlink eth2 to ce02, and eth2 shows outbound discards. They follow the traffic level and run at about 15% of what ce01 sends on eth2. That matches the engineer's "one ping in six" at every packet size. ce02 receives almost exactly what ce01 sent, so the packets are dropped on ce01's own egress. There are no interface errors anywhere.
- **Why it isn't an MTU problem:** the loss isn't size-dependent, and the MTU is 1600 on the carrier and interlink ports of all three CEs.
- **Why the customer sees stalls:** large transfers suffer from steady loss and stall, while small tests mostly get through.
- **Unconfirmed:** the class-of-service query on ce01 timed out, and the queue and extensive interface output had no counters. The most likely cause is a queue, shaper or policer on ce01 eth2, but I couldn't see it.

Next steps, all of which I put in the diagnosis:
- Escalate the line outage to the carrier.
- Inspect ce01 eth2 egress for a queue, shaper or policer.
- Check ce02 eth1 and the bb04 path under the full failover load.
- Re-run the ping test across the sites at several sizes once the drops are fixed.

I also noted that the customer's two lines share ce01's interlink port, so failover is not fully independent. The long-standing CE and BGP alarms in Zabbix are unrelated to this ticket.
