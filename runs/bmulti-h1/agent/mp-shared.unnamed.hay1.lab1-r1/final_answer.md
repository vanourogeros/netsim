<!-- cost_usd=0.2714564 turns=26 duration_ms=42453 -->
I couldn't find a root cause. The one thing Glassmere and Fernvault share is VLAN 2248, and I have no evidence of a fault on it.

- **What they share:** Both have a customer port on the LOOM_FABRIC ELAN (VLAN 2248). Glassmere's is on mux-ash and Fernvault's is on mux-elm. That VLAN rides the West_Arc ring (ash, ivy, yew, elm). A third customer port, at mux-ivy, is on the same ELAN. Their other services are on different rings (West_Spur for Glassmere, East_Loop for Fernvault), so 2248 is the only overlap.
- **What the controller shows:** Everything on that path is up. Both rings are idle, and the only blocking port is the expected one at mux-yew. I saw no protection switch.
- **What I couldn't check:** I had no error, utilisation or latency telemetry, so I can't say whether the slowness is still happening. The service-trail calls failed with a 500.
- **Likely cause:** A degraded but not down link on the West_Arc ring, or another customer saturating the shared ELAN. This is a hypothesis, not a finding.

I submitted the diagnosis with confidence 0.3. The next steps are to:
- Pull port counters for the West_Arc ring ports and the VLAN 2248 customer ports over the last 24 hours.
- Check the ring's event history and the optics.
- Check the third customer's traffic on the ELAN.
- Confirm with both customers whether the slowness is still happening.

I also noticed a stale port on mux-elm, ETH-2-4-3 (`fvi_er_03_loom_old`), that is still up. It isn't tied to this ticket.
