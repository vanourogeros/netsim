<!-- cost_usd=0.3611809000000001 turns=27 duration_ms=51951 -->
The carrier access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at 17:44:30Z, and it was still down at 17:46. The two sites are only partly reachable, and I could not confirm why some traffic is lost. I've submitted the diagnosis with confidence 0.55.

- **Outage:** Both ends show the line down, and the ce01–bb03 IS-IS adjacency dropped at the same moment. It is a physical or carrier fault, not a config change. No monitoring alert fired for it.
- **Failover:** ce01's traffic now goes over the single interlink to ce02 and out ce02's access line to bb04. That interlink is a single path (IS-IS metric 500). It carries up to about 20 Mbps and shows small tx drops and backlog on ce01 and ce02 eth2.
- **"Different routes":** the assumption is wrong. Both access lines are Carrier-A and sit on the same backbone ring.
- **Possible cause of the loss (unconfirmed):** the interlink has IS-IS hello padding disabled and an MTU of 1600 in NetBox. That could hide an MTU mismatch on sw1/sw2, which I couldn't see. Full-size packets (about 1,500 bytes) do appear in the flows, so any problem there is not total.

**For the engineer on duty:**
1. Open a Carrier-A ticket for ACC-001, ask for a line test, and ask whether ACC-001 and ACC-002 share a duct.
2. Check MTU, errors and drops on sw1 and sw2, and run a large-packet DF ping across the interlink.
3. Add alerting for access-line carrier loss.
4. Keep the ticket open until ACC-001 is back and traffic moves off the interlink.
