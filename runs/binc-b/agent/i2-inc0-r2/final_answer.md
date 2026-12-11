<!-- cost_usd=0.7388218 turns=55 duration_ms=118678 -->
I've submitted the diagnosis. The line fault is confirmed, but I couldn't find a cause for the customer's partial traffic loss on our side (confidence about 0.6).

**Status: ongoing.** The access line between ce01.custa eth1 and bb03 eth3 has been down since 11:17:51 UTC and was still down at 11:19:41.
- **Where the fault is:** on the bb03 side. bb03 eth3 isn't even admin-up at the operating-system level, while ce01 eth1 is admin-up but gets no signal from the line. Both ends and their routing adjacencies dropped at the same moment, and nothing in the logs or the inventory change log explains it.
- **Not in the optical system:** this line isn't recorded in the optical controller, and the four services that are there are all up.

**Failover worked inside our network.**
- Routes moved over within about a second. ce01 now reaches site B over the interlink to ce02, then bb04 and the core to ce03; the return path works the same way.
- The label path is complete at every hop, and BGP, LDP and IS-IS are all up.
- I found no loss on the backup path: zero errors or discards on every interface along it, consistent MTUs (1600 at the edge, 9100 in the core), and traffic counts that match from hop to hop.
- ce02's line to bb04 never went down, so the two site-A lines didn't fail together.

**Open point:** "some traffic passes, much does not" isn't explained by anything I can see. The likeliest causes are on the customer side, such as their stateful firewalls reacting to the path change, or a setup that depends on the ce01 line. The drop in traffic after the outage could also just be traffic falling away after flows were interrupted.

**Next steps:**
1. Raise a fault for the ce01–bb03 line: check whether the bb03 port was shut or lost its transceiver, and check the physical circuit to ce01.
2. Tell the customer site A has no redundancy until the line is fixed.
3. Ask them for specific failing flows and their firewall session logs.
4. Once the line is restored, check that routing comes back on it and traffic returns to the primary path.
5. Record the physical routes of both site-A lines; today the claim that they take different routes can't be checked.

Other open alarms (other customers' BGP sessions and access links, plus a new link down on bb06 to ce047.org029 at 11:19:13) look unrelated. The burst of startup logs at 11:16:30 is a routing-software restart on all routers.
