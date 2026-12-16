<!-- cost_usd=0.47647670000000003 turns=40 duration_ms=75533 -->
I've submitted the diagnosis, but it's only partly proven. My confidence is about 0.4.

- **Link outage:** ce01's access line to bb03 (Carrier-A circuit ACC-001, ce01 eth1 to bb03 eth3) went down at about 00:32 UTC. It came back at 00:34:20 and dropped again at 00:35:20. Zabbix shows it down now.
- **Failover path:** ce01 now reaches the other site through its interlink to ce02, then ce02's access line to bb04. From bb04 there are two equal-cost paths to ce03: via bb05 and direct to bb06. Almost all the failover traffic, about 1.8 Mbit/s, goes via bb05.
- **Possible loss point:** bb05 receives about 1.8 Mbit/s from bb04 but sends only about 0.29 Mbit/s towards bb06. There are no error or discard counters on either router, so any loss would be silent. This fits the symptoms: about one ping in six lost at every packet size, large transfers stalling, small tests mostly working.
- **Not confirmed:** I couldn't run ping or traceroute, so I didn't reproduce the loss. I didn't find a root cause inside bb05. Ciena returned no alarms, but little of it was searchable. I also couldn't confirm whether the two access lines share a physical route. Both are Carrier-A.
- **Status:** the customer problem is probably still present.

Recommended next steps:
- Raise a fault with Carrier-A for ACC-001, and ask whether it shares a route with ACC-002.
- Ping and traceroute from ce01 or ce02 to ce03 via bb05 and via bb06 separately, to see which leg loses packets.
- Inspect bb05's MPLS forwarding and hardware drop counters.
- Once bb05 is confirmed lossy, consider steering traffic onto the direct bb04 to bb06 path with a metric change, with change approval.
