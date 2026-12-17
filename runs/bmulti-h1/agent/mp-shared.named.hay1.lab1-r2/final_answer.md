<!-- cost_usd=0.16988209999999998 turns=24 duration_ms=31179 -->
**Short answer: yes, the two universities share transport, but I couldn't find a fault.**

- **What they share:** Glassmere's LAG is on mux-ash and Fernvault's is on mux-elm. Both sit on the LOOM_FABRIC EVC (VLAN 2248). That EVC is protected by the West_Arc G.8032 ring (ash, ivy, yew, elm). Traffic between them most likely uses the direct mux-elm to mux-ash link.
- **Ring and link state:** The ring is idle, with no protection switch. The blocking port on mux-yew is normal. All the LAGs, member ports, ring ports and links I checked show up.
- **Other services:** Glassmere's edge service and Fernvault's archive service are on separate rings (West_Spur and East_Loop). They don't connect the two customers.
- **What I couldn't check:** My tools have no counters, utilisation or optical power data. I couldn't confirm the slowness or tell whether it is still happening. My confidence is low, about 0.3.

**Next steps:**
- Pull errors and utilisation on the mux-ash and mux-elm ring link ports (ETH-2-11-1 on ash, ETH-2-10-1 on elm).
- Check optical power on the ring-link optics.
- Check whether another tenant on VLAN 2248 is saturating the ring.
- Look at the G.8032 event log on mux-yew for a switch-and-revert this morning.
