<!-- cost_usd=0.19509440000000003 turns=30 duration_ms=35913 -->
I found one thing Glassmere and Fernvault share, but no root cause, and the diagnosis is submitted at low confidence (0.3).

- **What they share:** Both reach us through the same EVC, VLAN 2248 "LOOM_FABRIC", on the G.8032 ring West_Arc. That ring runs mux-ash, mux-ivy, mux-yew and mux-elm. Glassmere's bundle is on mux-ash and Fernvault's is on mux-elm. TSU is also on this EVC at mux-ivy, so ask them whether they are slow too.
- **Their other bundles:** Glassmere's edge bundle is on the West_Spur ring (VLAN 2251). Fernvault's archive bundle is on the East_Loop ring (VLAN 2310).
- **What looks healthy:** The controller shows every bundle, port and UNI up. The ring is idle, with the blocking port on mux-yew as expected.
- **Why it isn't conclusive:** I found no live telemetry, such as errors, utilisation or drops, so I can't say whether the slowness is still happening. The service trails for the two EVCs on this ring failed with a 500 error.
- **NetBox changelog:** The only recent entries are a batch of cable records (cables #333 to #338) created at 08:22, after the ticket was opened. They don't look like the cause, but check whether they match any physical work.

**Next steps for you:**
1. Check error counters and utilisation on the West_Arc ring ports and on VLAN 2248.
2. Look for a loop or traffic storm on VLAN 2248, including the lab EVC (VLAN 2249) that shares the ring.
3. Check the G.8032 event history for a recent protection switch.
4. Check the member ports of both customers' bundles for errors.
