<!-- cost_usd=0.39958309999999997 turns=35 duration_ms=59742 -->
I've submitted the diagnosis. Confidence is low (0.4), because I couldn't pin down why the failover is incomplete.

- **What's wrong:** The Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) is down and was still down at 00:37 UTC. It flapped from 00:32:15, came back at 00:34:20, then dropped again at 00:35:20.
- **Effect:** ce01 has no other uplink. Its traffic now goes over the eth2 interlink to ce02 and out the single line to bb04. That fits slow large transfers that stall, while small tests work.
- **Not confirmed:** I found no errors or discards on bb03, bb04 or bb06, so I didn't find the loss point or prove an MTU or loss problem on the failover path.
- **Diversity doubt:** The optical inventory suggests the two lines may not be fully diverse. REB5-6500-B carries both bb02–bb03 and bb06–bb01, but no optical alarms were visible.

I recommended these next steps:
- Open a fault with Carrier-A on ACC-001.
- Ask Carrier-A to confirm the physical routes.
- Run DF-bit size-sweep pings from ce01 to ce03 to find where large packets stall.
- Check the optics on the ce01 and bb03 ends.

I also noted unrelated stale Zabbix problems on other CEs and some NetBox changes dated after the ticket time, which I haven't verified.
