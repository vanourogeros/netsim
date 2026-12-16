<!-- cost_usd=0.1303222 turns=26 duration_ms=28008 -->
Yes, Glassmere and Fernvault share transport, but I couldn't find the cause of the slowness. The diagnosis is submitted with low confidence (0.4).

- **Shared path:** Glassmere is on mux-ash and Fernvault is on mux-elm. Both ride the same LOOM_FABRIC EVC (VLAN 2248) and the same G.8032 ring, West_Arc. TSU, a third tenant on mux-ivy, is on the same EVC.
- **Current state:** The controller shows no fault. Every link, LAG member and ring port is up. The ring is idle, and the only blocked port is the normal one on mux-yew.
- **What I couldn't see:** I had no error, utilisation or latency data, so I can't tell whether the slowness is still happening. The ring or EVC is the likely place for a shared cause such as congestion or a degraded optic.
- **Next steps:**
  - Pull counters and optical power on the ring ports.
  - Check the ring logs for protection switches.
  - Check whether TSU is saturating the EVC.
  - Ask the customers for their time window.
- **Side notes:**
  - The service-trail calls failed with 500 errors, so I used the FRE and TPE data instead.
  - NetBox logged cable creations for the four ring links (cables #307–310) at 16:31:27–28, as the ticket was opened. They look like inventory seeding, but it's worth confirming nobody was recabling the ring.
