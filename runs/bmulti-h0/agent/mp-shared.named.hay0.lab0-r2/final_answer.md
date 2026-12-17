<!-- cost_usd=0.1103316 turns=23 duration_ms=26086 -->
Yes, Glassmere (GMU) and Fernvault (FVI) share transport. I couldn't find the cause of the slowness, and I can't say whether it is still happening.

- **Access:** each customer has its own access link. GMU is on `GMU_BUNDLE` at mux-ash (Ash Quay). FVI is on `FVI_BUNDLE` at mux-elm (Elm Rise). Both bundles are up.
- **Shared part:** both customers ride the LOOM E-LAN on VLAN 2248. It is protected by the G.8032 ring West_Arc, which runs over mux-ash, mux-ivy, mux-yew and mux-elm. Congestion or errors on a ring segment or on that VLAN would slow both at once.
- **What looks healthy:** all four ring links are up. The ring state is idle, and the only blocking port is the expected one on mux-yew. I found no switchover, link-down or alarm.
- **What I couldn't see:** I had no throughput, error or utilisation data, so I couldn't see the slowness itself. The service-trail call also failed with a 500 for both bundles.
- **NetBox:** cables #312 to #314, which cover the ring links, were logged at 08:19Z. That is the minute the ticket opened. It looks like documentation of existing cabling, so it is probably unrelated, but worth confirming who did it and whether any physical work took place.

I submitted the diagnosis at 0.5 confidence. The next step is to pull port counters, errors and optical levels on the ring ports, check VLAN 2248 utilisation, and check ring history for protection switches. Also check whether the mux-ivy UNI is slow too, since that would point at the ring rather than either customer.
