<!-- cost_usd=0.11243399999999999 turns=23 duration_ms=27449 -->
Glassmere and Fernvault do share transport, but I couldn't find the cause of the slowness. I submitted the diagnosis with confidence 0.3.

- **Shared path:** Glassmere's LAG is on mux-ash and Fernvault's is on mux-elm. Both muxes sit on the West_Arc G.8032 ring (West_LOOM_VR3). That ring is made up of mux-ash, mux-ivy, mux-yew and mux-elm, and it carries the LOOM_FABRIC VIDs 2248 and 2249.
- **Current state:** Everything I could query is healthy. All four ring links and the ring-port TPEs I checked are up. The ring is idle, with only the normal blocking port on mux-yew. Both customer LAGs have both members up.
- **Gap:** I had no error-counter, utilisation or latency data, so I can't say whether the slowness is still happening.
- **Other findings:** Glassmere's edge bundle on mux-oak is on a different ring, West_Spur, which is also healthy. Neither tenant has circuits linked in NetBox. I didn't check the NetBox changelogs for recent changes.

Next steps: pull error and utilisation counters on the West_Arc ring ports on mux-ash and mux-elm. Check both LAGs for an uneven split between members. Look for another tenant saturating LOOM_FABRIC. Review recent NetBox changes on those muxes.
