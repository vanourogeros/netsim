<!-- cost_usd=0.39276589999999995 turns=34 duration_ms=50470 -->
Diagnosis is submitted. Summary for the engineer on duty:

- **Cause:** ce01's access line ACC-001 (to bb03:eth3, Carrier-A) lost carrier at 17:44:30Z and is still down. This looks like a carrier-side fault. I found no device errors and no alert in monitoring.
- **Why failover was incomplete:** ce01's BGP sessions to bb01 and bb02 ride that line. Both expired their hold timers at 17:44:38–39 and only came back at 17:45:45–46. Traffic was disrupted for about 70 s and only partly delivered until the routes reconverged.
- **Now:** all IS-IS adjacencies are up on ce01, ce02 and bb01–bb06, and ce01's BGP and LDP sessions are re-established. ce01 carries everything over the interlink to ce02 and then ACC-002 to bb04, so it has no redundancy. There are some tx drops on the interlink (eth2, about 20 Mbps peak).
- **Not confirmed:** I could not prove end-to-end delivery is clean now. Confidence is about 0.5.
- **Next steps:**
  - Open a fault with Carrier-A for ACC-001.
  - Ask whether ACC-001 and ACC-002 share a duct or node, since the customer believed they were diverse.
  - Watch the interlink for drops.
  - Consider BFD or tighter timers for faster failover.
  - Correct the stale "sw1/sw2.custa-s1" interlink descriptions and add the circuit to NetBox.
