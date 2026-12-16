<!-- cost_usd=0.1306744 turns=22 duration_ms=33508 -->
Yes, the two universities share transport, but I couldn't find a fault, so the cause of the slowness is still unknown.

**What they share**
- Glassmere (GMU) connects at mux-ash (Ash Quay) through a two-port LAG, GMU_BUNDLE. Fernvault (FVI) connects at mux-elm (Elm Rise) through its own two-port LAG, FVI_BUNDLE. The two access LAGs are separate.
- Both carry VLAN 2248 into the same LOOM EVC (FRE 69351, "LOOM_FABRIC"). A third customer port on mux-ivy is also on it.
- That EVC is protected by the G.8032 ring West_Arc, which runs ash → ivy → yew → elm → ash. Traffic from both customers crosses the shared ring links and the shared EVC.

**What looks healthy**
- All four ring links, the EVC, and every GMU and FVI access port and LAG member report up.
- The ring is idle, with no protection switch. The only blocking port is the normal one on mux-yew.
- The NetBox cabling matches the ring. The latest changelog entries look like a bulk cable load, not a real change.

**What I couldn't check**
- I had no utilisation, error or latency data, so I can't say whether the slowness is still happening.
- The service-trail calls for both bundles failed with a 500 error ("response truncated").

**Most likely area**
The likely cause is congestion or errors on a shared ring segment or on the LOOM EVC, for example a heavy flow from the mux-ivy port. That is a guess, not something I confirmed.

**Next steps (in the diagnosis I submitted)**
- Pull error and utilisation counters for the ring ports.
- Check the EVC for policer drops.
- Check the access LAGs for uneven load across members.
- Look at the mux-ivy port.
- Confirm the start time and which destinations are slow with both customers.

I submitted the diagnosis with confidence 0.3.
