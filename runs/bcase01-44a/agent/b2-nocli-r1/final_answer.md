<!-- cost_usd=0.5485292 turns=37 duration_ms=59625 -->
I've submitted the diagnosis. I'm not certain of the cause of the partial loss.

- **Confirmed:** ce01.custa's carrier access line (ACC-001, ce01 eth1 to bb14 eth3) went down at 19:00:15Z and was still down at 19:02Z. IS-IS on both ends dropped at the same moment.
- **Failover path:** ce01's traffic now goes over the interlink to ce02 and out ce02's single uplink to bb21. Both lines are with Carrier-A, on adjacent backbone nodes (bb14 and bb21). I saw load up to 20-27 Mbps, tx drops and backlog on both interlink ends. Many flows from 172.20.1.10 have no matching replies.
- **Core:** The core between bb14 and bb21 is clean, so the loss is on the failover path.
- **Not confirmed:** I couldn't tell whether the partial loss comes from congestion, an interlink MTU problem, or the two lines sharing a physical route. I put confidence at about 0.5.
- **Next steps:** Open a fault with Carrier-A on ACC-001 and ask whether it shares a duct with ACC-002. Check the interlink MTU and drops on ce01/ce02 eth2. Also check whether the ce01–ce02 LDP session is still up; its count dropped in the last sample.
