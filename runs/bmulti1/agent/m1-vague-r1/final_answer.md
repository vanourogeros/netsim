<!-- cost_usd=0.2050594 turns=28 duration_ms=42312 -->
I couldn't find the cause of the slowness. The diagnosis is submitted with low confidence (0.2).

**What Glassmere and Fernvault have in common:**
- Both ride the same ELAN service, "LOOM_FABRIC" (VLAN 2248). It runs over the G.8032 ring "West_Arc", which links mux-ash, mux-ivy, mux-yew and mux-elm.
- Glassmere comes in at mux-ash and Fernvault at mux-elm. A third customer, TSU, is also on this service at mux-ivy and hasn't reported a problem.

**What looks normal:**
- Every LAG, member port, ring port and ring link shows up.
- The ring is idle. The blocked port sits on mux-yew, on the link between mux-ivy and mux-yew, which is normal.
- NetBox cabling matches the ring.
- The NetBox changelog shows only a bulk creation of the ring devices and cables at about the time the ticket was opened. I saw no earlier edits.

**What I couldn't check:**
- I had no port counters, errors, utilisation or ring event history, so I couldn't look at the slowness directly.
- The service trail for the shared service failed with a 500 error, so I couldn't trace it end to end.
- I can't say whether the problem is still happening.

My unconfirmed guess is something on the shared ring or service, such as congestion, errors, or a ring topology change that has since reverted.

**Next steps:**
1. Pull counters and G.8032 event history for the last 24 hours on the ring ports on all four muxes.
2. Check whether the ring switched or reverted this morning.
3. Check LAG member balance on both customers' bundles.
4. Ask TSU whether they see slowness too.
5. Retry the service trail for the shared service.
