<!-- cost_usd=0.1214083 turns=19 duration_ms=26538 -->
Yes, the two universities share transport, but I couldn't find what is making their transfers slow.

- **Where they connect:** Glassmere's two-port LAG (GMU_BUNDLE) is on mux-ash at Ash Quay. Fernvault's two-port LAG (FVI_BUNDLE) is on mux-elm at Elm Rise.
- **What they share:** Both ride the same LOOM_FABRIC service, VLAN 2248. It is protected by one G.8032 ring, West_Arc, which runs ash → ivy → yew → elm → ash. The third service endpoint is on mux-ivy, where TSU connects.
- **Likely common point:** With the ring idle, Glassmere–Fernvault traffic takes the direct mux-ash ↔ mux-elm link. That link is mux-ash ETH-2-11-1 to mux-elm ETH-2-10-1.
- **Current state:** Everything the controller shows is up. That covers the ring links, ring ports, LAG members and services. The ring is idle, and the only blocked port is the expected one on mux-yew.
- **Limits:** I had no throughput, error or utilisation telemetry, so I can't say whether the slowness is still happening. I put confidence at 0.4.

I submitted the diagnosis with these next steps:
- Check utilisation, errors and optical levels on the ash–elm link and on the customer ports.
- Look at what TSU, the third endpoint on the shared VLAN, is sending.
- Check the mux logs for recent ring protection switches.
- Ask the customers for the time window and the traffic they were moving.

NetBox also shows four ring cables (#311–#314) created within the same second, just after the ticket opened. That looks like an inventory sync, not a change in the field.
