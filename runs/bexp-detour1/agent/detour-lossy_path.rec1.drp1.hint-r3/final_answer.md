<!-- cost_usd=0.4048436000000001 turns=23 duration_ms=51502 -->
I've submitted the diagnosis. The cause is a likely drop or policing problem on ce01's failover path, with 0.55 confidence.

- **Line outage:** ce01.custa eth1 to bb03 eth3 (circuit ACC-001, Carrier-A) went down at about 00:32Z. It came back at 00:34Z and dropped again at 00:35Z, so it is still down and flapping.
- **Loss on the failover path:** ce01 now sends traffic over its eth2 interlink toward ce02, which uses bb04. That port had no discards before the failover. Since about 00:33Z it has discarded 40 to 350 packets per second, and it was still discarding about 28 to 48 per second at the last sample (00:37Z).
- **Not plain congestion:** traffic on eth2 is only about 1.7 Mbps. That fits the roughly 1-in-6 loss at every packet size and the stalled bulk transfers.
- **Not the backbone core:** none of the other ports I checked on ce01, ce02 or bb01 to bb06 show errors or discards.
- **Interlink not documented:** NetBox only got the interlink cabling at 00:41Z, so the two lines were not as independent as the customer believed. The failover depends on the interlink through the customer's switches.
- **Mechanism not confirmed:** I did not confirm the exact cause on the device. The command library was too large to search effectively. It could be a queue, policer, speed/duplex or MTU problem on ce01 eth2 or on the customer switches. NetBox lists the switches at MTU 1500 while the routers use 1600.

**Recommended next steps:**
- Check the egress queue, policer, speed/duplex and MTU on ce01 eth2.
- Check the interface counters and rate limits on sw1.custa-s1 and sw2.custa-s1.
- Open a ticket with Carrier-A for ACC-001.
- Re-run the ping test at several packet sizes over the interlink path.
- Verify whether the two access lines share a carrier route.

Many other CE BGP and link problems in Zabbix are unrelated. They have been open for days, apart from one burst around 00:31Z when all devices restarted.
