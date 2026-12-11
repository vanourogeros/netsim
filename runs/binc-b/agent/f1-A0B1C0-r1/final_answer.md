<!-- cost_usd=0.4302896 turns=36 duration_ms=68223 -->
The ce01.custa line to bb03 (Carrier-A ACC-001) is down, and it was still down when I checked at 11:19 UTC. I could not find why traffic is only partly passing.

- **What failed:** ce01 eth1 and bb03 eth3 went down at about 11:17:51 UTC. The IS-IS adjacency dropped on both ends at the same moment.
- **Current state:** ce01 now reaches the backbone only through its interlink to ce02, then ce02's line to bb04. The ce02 and ce03 lines are up, and so are ce01's BGP sessions to bb01 and bb02.
- **Optical layer:** Ciena shows no alarms on the equipment I could see. It has no service or port for the ACC lines or bb03, so I could not trace ACC-001's optical path. That leaves the carrier line or the bb03 port as the possible fault.
- **Partial failover:** I did not establish the cause. The customer's belief that the lines take different routes may be wrong, but NetBox has no circuit terminations to check it. The other possibility is that ce01's traffic is now all on the ce02 line and interlink. I saw no discards or loss on the ce02 and ce03 interfaces.
- **Possible related event:** the bb06 link to ce047.org029, another customer, also went down at 11:19:13. That is about 80 seconds after the ce01 line failed. It could be a coincidence or a shared carrier problem.

I submitted the diagnosis with confidence 0.4. The recommended next steps are:
- Open a fault with Carrier-A on ACC-001.
- Ask Carrier-A for the physical routes of all three lines.
- Check the bb03 and ce01 ports and optics.
- Check routing and labels between the two sites on ce01, ce02, ce03, bb04 and bb06.
