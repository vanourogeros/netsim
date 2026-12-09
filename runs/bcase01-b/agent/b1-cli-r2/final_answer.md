<!-- cost_usd=0.382316 turns=35 duration_ms=49197 -->
I submitted the diagnosis, but I could not confirm why traffic between the two sites is only partly getting through. My confidence is about 0.4.

- **The outage:** ce01.custa's access line ACC-001 (eth1 to bb03) went down at 17:44:30 and is still down. No monitoring alert was raised for it, which is worth checking separately.
- **Failover:** ce01 has failed over to its eth2 interlink via sw1.custa-s1 to ce02.custa, then ce02's access line to bb04. ISIS, LDP and BGP are up on that path, and ce01 has routes to all the other prefixes.
- **Core:** every backbone ISIS adjacency on bb01–bb06 is up, so I found no core link failure.
- **Partial loss:** the only loss I could see is on ce01's eth2. It drops about 15 packets per 5-second interval and builds a small queue (up to about 3 KB) during bursts, peaking at about 20 Mbps. ce02's interfaces show no drops.
- **Diversity:** the two lines are not really diverse. ACC-001 lands on bb03 and ACC-002 on bb04, which are adjacent core routers. The backup also depends on the single interlink through the sw1 and sw2 switches.

The interlink switches are not in the tools I can query, so I could not check their MTU or rate limits. That is where I would look first. A shared carrier path under the two access lines is the other possibility.

Recommended next steps:
1. Ask Carrier-A for the status and physical route of ACC-001, and whether it shares a route with ACC-002.
2. Check the ce01–ce02 interlink and the switch ports for MTU, shaping and errors, and test with large-packet pings.
3. Once ACC-001 is back, confirm ISIS re-forms on eth1 and traffic leaves eth2.
4. Plan real path diversity for the second line.
