<!-- cost_usd=0.5469605000000001 turns=49 duration_ms=97358 -->
I've submitted the diagnosis. The ACC-001 line outage is confirmed and still ongoing, but I couldn't find why so much customer traffic is being dropped. My confidence is about 0.4.

- **Outage:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32:15Z on 2026-12-16. The IS-IS adjacency dropped on both ends, and ce01's BGP sessions flapped and then came back up over the interlink to ce02.
- **Failover:** Routing has reconverged. ce01 now reaches site B (ce03) through ce02 and bb04. All other custa access and core links are up, and the Ciena optical services show up with no alarms.
- **Unexplained loss:** The only anomaly is intermittent outbound discards on ce01 eth2 (the interlink to ce02). Traffic on that link is only about 1.7 Mbps on a 10G port, so it doesn't look like plain congestion.
- **Line diversity:** I couldn't confirm that the two lines are really diverse. The Ciena data doesn't show their carrier paths, and both lines share the same backbone transit through bb04. The shared-path explanation is a guess, not something I proved.

I couldn't get the optical service trail (the call returned a 500 error).

The recommended actions are:
- Raise the ACC-001 fault with Carrier-A and ask for the physical path of both lines.
- Test the ce01–ce02 interlink for the discards, including MTU and large-packet pings.
- Test traffic in both directions between the three sites to find which flows are dropped.
- Retry the optical trail and check for degradation there.
- Tell the customer they have no redundancy until ACC-001 is restored.
