<!-- cost_usd=0.3330681 turns=14 duration_ms=37110 -->
bb05 restarted completely and without warning at 11:31:26 UTC. It was back up about 35 seconds later, and everything has recovered. Nothing needs fixing right now, but we don't yet know why it restarted, so that still needs to be found.

- **What happened:** At 11:31:26 bb04, bb06 and ce04.custb all lost their links to bb05 at the same moment. bb01 and bb02 dropped their BGP sessions to it, and it stopped answering ping. bb05 logged nothing before it went down.
- **Why it looks like a full restart, not one process crashing:** At 11:32:01 all of bb05's routing processes started fresh, and its uptime was 61 s at 11:33:01.
- **Recovery:** Routing to its three neighbours came back at 11:32:02. BGP to bb01 came back at 11:32:37 and to bb02 at 11:32:45. Every alarm from the burst has cleared, and there are no active alarms on bb01–bb06 or ce01–ce05.
- **Customer impact:** ce04.custb (customer B) connects only through bb05, so that site lost service for about 70 s (11:31:26–11:32:39). Other traffic was re-routed around bb05 through bb04 and bb06.

**To do:**
1. Check the host for why bb05 restarted: container restart, out-of-memory kill, power, or someone doing manual work. There's no matching change in NetBox; if it was planned, record it.
2. Keep an eye on bb05's uptime for further restarts.
3. Tell customer B about the ~70 s break, and consider giving ce04 a second uplink.
4. Look separately at ce04.custb's BGP process crashing at 11:28:51. Automatic restarts kept failing until 11:30:27.

**Not related to this ticket:**
- At about 11:16:30 the routing software started up on every router at once, which looks like the environment starting. That caused an earlier round of BGP alarms.
- The bb03–ce01 link went down and up between 11:17:51 and 11:19:56.
- The bb06–ce03 connection was down between 11:21:04 and 11:22:32.
- About 20 alarms on other customer routers have been open since October/November.
