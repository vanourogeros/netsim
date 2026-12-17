<!-- cost_usd=0.1263398 turns=27 duration_ms=31894 -->
Yes, Glassmere (GMU) and Fernvault (FVI) share transport, but I couldn't find a cause for the slowness. Nothing looks broken, and I can't tell whether it's still happening.

- **What they share:** Both reach LOOM through the same G.8032 ring, West_Arc. GMU attaches at mux-ash and FVI at mux-elm. The ring runs mux-ash, mux-ivy, mux-yew and mux-elm, and the elm–ash link is the direct hop between the two customers.
- **Status of the ring and customer links:** The ring is idle. The only blocking port is the expected one on mux-yew. All four ring links and every ring-port TPE report up. Both customer bundles are up with both members up.
- **What I couldn't check:** The optical controller gave me no throughput or error telemetry. That means I can't see congestion, errors or a speed or duplex mismatch on the ring, which are the most likely causes of slow transfers. I also didn't check the NetBox changelog or the LOOM service side.

Confidence in the diagnosis is low, about 0.3.

I recommended pulling counters on all the ring ports, starting with the elm–ash link. I also recommended checking for heavy traffic on the LOOM lab service, which shares the ring, and for any config changes this morning.
