<!-- cost_usd=0.236643 turns=23 duration_ms=44055 -->
I've submitted the diagnosis. My confidence in it is only moderate (0.4).

- **What failed:** The access line from ce01.custa eth1 to bb03 eth3 (ACC-001) went down at about 11:17:51 UTC. Both ends logged the IS-IS adjacency dropping within 20 ms, and bb03 logged "Network is down" on eth3. That points to a loss of carrier on the line itself. It was still down when I picked up the ticket, at about 11:19 UTC.
- **What is healthy:** The BGP sessions from all three custa routers to bb01 and bb02 re-established at 11:17:03 and stayed up. The Ciena optical layer showed nothing wrong. All 16 termination points and the two transport services I checked reported up.
- **Why failover is incomplete:** The surviving lines are lopsided. ce03 and ce02 receive about 2.2 Mbps and 1.4 Mbps but send only about 76 kbps and 50 kbps. The lines may also not be as diverse as the customer believes. Both surviving lines appear to run over the same Ciena shelves as the failed one. I couldn't confirm this, because the service trail query failed and NetBox has no circuit terminations or cable records for the lines.
- **What I didn't establish:** I did not find the physical cause of the carrier loss, and I did not confirm whether inter-site traffic is still being lost.
- **Unrelated findings:**
  - bb06's link to ce047.org029 went down at 11:19:13.
  - Many other customer routers show BGP down, some for days.
  - A NetBox change re-described the ce01 and ce02 interlinks as going to customer switches, which doesn't match what the routers show.

For the engineer on duty:
1. Check the optics, patching and carrier hand-off on ACC-001, and open a carrier ticket if there is a loss of signal.
2. Get the real path of all three access lines from the carrier and look for a shared fibre or shelf.
3. Check routes and traffic asymmetry on ce01, ce02, ce03 and bb03, bb04 and bb06.
4. Keep the ticket open until ce01 eth1 is restored and inter-site traffic is confirmed normal.
