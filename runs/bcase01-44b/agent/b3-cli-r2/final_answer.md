<!-- cost_usd=0.5535492000000001 turns=30 duration_ms=46335 -->
I submitted the diagnosis, but it identifies the outage and not why traffic is partly failing. Confidence is about 0.45.

- **What failed:** ce01.custa's access line to bb14 (circuit ACC-001, Carrier-A) went down at about 19:14:59 UTC and is still down. ce01's eth1 reports down, and bb14 logged "Network is down" on eth3 at the same moment. I did not find the underlying fault (fibre, optic, port or carrier).
- **What ce01 does now:** its only IS-IS neighbour is ce02, so everything goes over the interlink and then ce02's single line to bb21. I saw no errors or queue drops on that path, only a small tx_dropped count on ce01 eth2.
- **The partial loss:** I couldn't find a second fault or confirm which flows are failing; flow records for the two site subnets returned nothing in the last 5 minutes. The likeliest reading is that both sites are now squeezed onto one line plus the interlink, which has a 500 IS-IS metric and `no isis hello padding`. That would also fit an MTU problem, which I didn't test.
- **Shared route:** I couldn't check the customer's belief that the two lines take different routes. NetBox lists the circuits but not their physical paths.
- **Noise, not cause:** many nodes restarted FRR at about 19:13 UTC, and zebra and LFA errors followed. No alerts fired in the last 24 hours, so monitoring didn't catch the line loss.

Next steps I recommended: raise a ticket with Carrier-A for ACC-001, ask whether ACC-001 and ACC-002 share a duct or node, and test end-to-end MTU on the interlink and the bb21 line.
