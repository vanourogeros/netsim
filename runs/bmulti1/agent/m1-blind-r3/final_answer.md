<!-- cost_usd=0.1241828 turns=21 duration_ms=27349 -->
Yes, Glassmere (GMU) and Fernvault (FVI) share transport, but I couldn't find the cause of the slowness. I have no telemetry (no counters, errors or utilization). Everything I could inspect reports healthy, so I can't say whether the slowness is still happening.

- **Shared service:** Both are customer-facing ports on the same LOOM_FABRIC service (VLAN 2248, a multipoint E-LAN). GMU connects at mux-ash (Ash Quay) and FVI at mux-elm (Elm Rise). A third customer port, TSU, is on mux-ivy.
- **Shared ring:** The service is protected by the G.8032 ring West_LOOM_VR3, which runs ash → ivy → yew → elm → ash. The ash–elm link is a direct hop on that ring.
- **Ring state:** The ring is idle, with no protection switch. Seven ring ports are forwarding, and the only blocking port is the normal one on mux-yew. All links and both customers' 2-member LAGs are up.
- **Likely candidates:** I suspect congestion or errors on a ring link or on the shared service, but that is a guess, not something I saw.

I submitted the diagnosis with confidence 0.4. Next steps are to pull error and utilization counters on the ring ports and the GMU and FVI LAG members. The next checks are for a policer on VLAN 2248 or a heavy talker such as the mux-ivy port, and for ring or RAPS log events from this morning.

NetBox also shows no circuits recorded for the GMU or FVI tenants, so the inventory is incomplete for them. It has recent ring cable records (#308–#310), but nothing in the change log explains the slowness.
