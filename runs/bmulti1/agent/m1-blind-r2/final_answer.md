<!-- cost_usd=0.1242078 turns=22 duration_ms=30515 -->
Yes, Glassmere and Fernvault share transport. I couldn't find a cause for the slowness, and I can't tell whether it's still happening.

**What they share**
- Both universities connect to the same LOOM_FABRIC service, an ELAN EVC on VLAN 2248.
- That EVC runs over the West_Arc G.8032 ring: mux-ash → mux-ivy → mux-yew → mux-elm → mux-ash.
- Glassmere connects to mux-ash through a two-member LAG, and Fernvault connects to mux-elm through a two-member LAG. Both members of each LAG are up.
- A third customer, TSU, also connects to the same EVC at mux-ivy.

**What I didn't find**
- The ring is idle and every ring port I checked is up. The only blocking port is the RPL owner on mux-yew, which is normal for an idle ring.
- The controller shows no fault, no ring protection switch and no port down.
- The NetBox change log shows only the creation of the four ring cables (#307–#310). I couldn't tie any of them to the slowness.

**Gaps**
- I had no performance telemetry, so I couldn't check errors, drops or utilisation.
- The service trail for both bundles failed with a 500 "response truncated" error.

**Next steps (confidence is low, about 0.4)**
- Check errors, discards and utilisation on the ring-port optics at all four muxes.
- Check the LOOM EVC bandwidth profile and policing counters, and look for a heavy talker on the TSU UNI.
- Check the customer-facing LAG ports for errors and uneven load across members.
- Check the logs for recent ring events.
