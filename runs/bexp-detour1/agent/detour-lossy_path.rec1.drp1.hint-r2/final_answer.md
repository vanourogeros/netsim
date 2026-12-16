<!-- cost_usd=0.6187677999999999 turns=47 duration_ms=88158 -->
The cause I found is packet loss on ce01's interlink to ce02, the path traffic takes during failover. That's my best reading, not a confirmed root cause, and I put confidence at about 0.55.

- **Link outage:** ce01 eth1 to bb03 eth3 (Carrier-A circuit ACC-001) went down at about 00:35:20Z. It is still down, so Carrier-A needs to repair it.
- **Failover path:** traffic to ce03's LAN now goes ce01 → ce02 (via eth2, the interlink) → bb04 → bb05 → bb06 → ce03. Errors and discards are zero on the backbone hops. The optical services are up.
- **Where the loss is:** only the egress of ce01 eth2 shows loss. Its output discards started when failover traffic began and rise and fall with the traffic rate. The other direction, ce02 eth2, shows no discards. That level of loss fits the roughly 1-in-6 ping loss at every packet size. It also fits the stalled transfers with working small tests.
- **Still present:** the discards were still non-zero in the last sample, so the problem is ongoing.
- **Not found:** I couldn't read ce01's QoS or interface config, because the command library had no suitable command. So I don't know whether a policer, a shaper, a bad cable or switch port, or a queue limit is behind the discards.
- **Two lines not independent:** NetBox now records the interlink as running through the customer switches sw1 and sw2. Those entries were logged at 00:41Z, after the ticket opened, so treat that detail with some caution. If it's right, the two lines are less independent than the customer believed.

Recommended next steps:
1. Inspect ce01 eth2 and the interlink: queue and policer config, duplex, cable and SFP, and the switch MTU of 1500 against the interlink's 1600.
2. Chase Carrier-A on ACC-001.
3. Re-run the full ping test at several packet sizes once the interlink is fixed.

I also noted other open Zabbix problems for unrelated devices. Those are in the diagnosis under other findings.
