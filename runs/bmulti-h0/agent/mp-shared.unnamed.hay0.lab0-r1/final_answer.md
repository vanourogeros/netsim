<!-- cost_usd=0.1630643 turns=25 duration_ms=35331 -->
I found what the two universities have in common, but not a cause. I submitted the diagnosis with low confidence (0.3).

**What they share.** Glassmere and Fernvault are on different muxes (mux-ash and mux-elm) and have separate LAG bundles. Both connect to the same shared service: VLAN 2248, labelled "LOOM_FABRIC". That service runs over the G.8032 ring "West_Arc", along with Tsu on mux-ivy.

**What looks healthy.** The ring is idle and all four ring links are up. All the bundles, member ports and customer ports are up. The blocked ring port on mux-yew is normal for an idle ring. I found no alarm or ring switchover.

**What I couldn't check.** I had no counters, utilisation or error data, so I couldn't confirm a fault. The service trail lookup also failed with a 500 error. My best guess is a performance problem (congestion, errors, or a loop on VLAN 2248 or a ring segment) that doesn't show up as a down state. The slowness is probably still happening.

**Next steps.**
- Pull port counters on the ring ports and the university bundles from about 06:00 UTC today.
- Check VLAN 2248 for loops or MAC flapping.
- Ask Tsu whether they are slow too, which would help narrow down the ring segment.
- Retry the service trail.
