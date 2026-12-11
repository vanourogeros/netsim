<!-- cost_usd=0.6947403000000001 turns=47 duration_ms=114098 -->
The cause of this ticket is a carrier line failure, and it's still down. Carrier‑A's access line ACC‑001 (ce01.custa eth1 to bb03 eth3) dropped at 11:17:51 UTC. I couldn't confirm from our side why some of the customer's traffic still isn't getting through.

**What happened**
- Both ends lost the link at the same moment, IS‑IS between ce01 and bb03 went down, and Zabbix raised link‑down on both ends at 11:17:54. Nothing was changed on our side, so this looks like a fault on the carrier's line.
- Neither Zabbix alarm has a recovery event, so site 1 is now running on its other line only: ACC‑002, via ce02.custa and bb04.

**Failover looks correct on our side**
- ce01's BGP sessions stayed up over its link to ce02.
- Every router I checked, from ce01 and ce03 across the backbone, has a working route and MPLS label to the other site's LAN (172.20.1.0/24 and 172.20.2.0/24).
- MTU is 1600 along the whole backup path.
- There are no errors or discards, and the optical core services are up.

**Why "some passes, much doesn't" is still open**
I found no second fault in the network. Two explanations fit:
1. Traffic being lost on the backup path in a way our counters don't show. From about 11:19:00, ce03 appears to send several Mbit/s toward site 1 while ce01 hands only a few kbit/s to the site‑1 LAN. The 5‑second counters are noisy, though, so this isn't proof.
2. The customer's firewalls dropping existing sessions. Traffic now enters and leaves site 1 through ce02, which these firewalls may treat as asymmetric.

I couldn't run ping or traceroute (they aren't in the command library), so I gave this diagnosis 55% confidence.

**Other findings**
- All three of this customer's lines come from the same carrier, Carrier‑A. Nothing in NetBox records that they take different physical routes, so "they were believed to take different routes" is unverified.
- bb04's two core uplinks (to bb05 and bb06) run between the same two optical shelves. That's a shared single point of failure, though both are healthy now.
- Other customers' CE outages are also open, for example ce047.org029, which went down at 11:19. They're not related to this ticket.

**Next steps**
1. Open a fault with Carrier‑A for ACC‑001 and get a repair time.
2. Ask Carrier‑A whether ACC‑001 and ACC‑002 really take different physical routes, and record the answer in NetBox.
3. Test end to end between the two site LANs (172.20.1.0/24 and 172.20.2.0/24) with full‑size packets.
4. Ask the customer to check their firewalls for drops from asymmetric routing or stale sessions.
5. After the repair, check that IS‑IS between ce01 and bb03 comes back and close the two alarms.
