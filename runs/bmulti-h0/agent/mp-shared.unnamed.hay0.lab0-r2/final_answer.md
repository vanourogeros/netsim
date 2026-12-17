<!-- cost_usd=0.1716177 turns=28 duration_ms=38608 -->
I couldn't find a cause for the slow transfers, and I can't say whether the problem is still happening. I've submitted the diagnosis with low confidence (0.15).

**What the two customers share:** Glassmere's GMU_BUNDLE is on mux-ash and Fernvault's FVI_BUNDLE is on mux-elm. Both sit on the same four-node ring, West_Arc, and the same shared Ethernet service (VLAN 2248), which also serves a third customer, TSU, at mux-ivy.

**What I checked:** everything looks healthy.
- Both bundles and all four member ports are up.
- All four ring links and every ring port on the four nodes are up.
- The ring is idle, with no protection switch. The only blocking port, at mux-yew, is the normal idle state.
- The shared service is up.

**What I couldn't see:**
- I had no throughput, error, utilisation or latency data.
- The service trail for the shared service failed with a 500 error.
- NetBox has no circuits or devices for either customer.

**NetBox change at 08:19 UTC today:** an admin added the Ivy Reach and Yew Spur sites, the mux-ivy and mux-yew devices, and ring cables #311–#314. It looks like documentation catching up, and I can't tie it to the slowness.

**Next steps:**
1. Pull interface counters (errors, discards, utilisation) from the ring and bundle ports for this morning.
2. Check whether TSU is also affected. If it is, the shared service or ring is the likely culprit.
3. Retry the service trail.
4. Check the bundles for uneven load or link-aggregation problems, since those slow traffic without any port going down.
5. Ask the admin who made the 08:19 change whether any matching live change was made on the ring.
