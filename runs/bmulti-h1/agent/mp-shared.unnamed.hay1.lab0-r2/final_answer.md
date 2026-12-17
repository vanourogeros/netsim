<!-- cost_usd=0.28971680000000005 turns=38 duration_ms=46918 -->
I couldn't find a fault. I've submitted a low-confidence diagnosis (0.25) that names what the two universities share but no root cause.

- **What they share:** Glassmere has a customer-facing port on EVC 2248 (LOOM_FABRIC) at mux-ash. Fernvault has one on the same EVC at mux-elm. A third customer, TSU, is also on it at mux-ivy. That EVC runs on the ring "West_Arc" (ring 16), along with Glassmere's EVC 2249.
- **What I didn't find:** Their other bundles (Glassmere's GMU_EDGE and Fernvault's FVI_ARCHIVE) are on different rings, so they aren't a common factor.
- **Current state:** At 08:19Z the optical controller showed every bundle member, port, EVC and ring port up. The ring was idle. The only blocking port was the normal one on mux-yew.
- **What I couldn't see:** The tools gave me no throughput, error or utilisation counters, so I couldn't observe the slowness itself. I also can't say whether it's still happening. The trail lookup for EVC 2248 returned a 500 error. The NetBox change log only shows cable records created at 08:21Z, after the ticket opened. I treated those as inventory seeding.

My best guess is congestion or errors on a ring link or a bundle member on West_Arc. I haven't verified that.

Next steps:
- Pull port counters for the West_Arc ring ports and the two bundles.
- Check whether TSU is also affected or is flooding the shared VLAN 2248.
- Look for ring protection events since this morning.
- Ask both customers for affected source and destination hosts and times.
