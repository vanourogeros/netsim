<!-- cost_usd=0.19287530000000003 turns=22 duration_ms=35577 -->
I couldn't find a cause for the slow transfers. I've submitted a diagnosis with low confidence (0.25).

**What Glassmere and Fernvault share:**
- Both ride the LOOM_FABRIC ELAN (VLAN 2248), which the West_Arc G.8032 ring protects.
- Glassmere's 2-member LAG is on mux-ash. Fernvault's 2-member LAG is on mux-elm. Both LAGs, all their members and the ring links are up.
- West_Arc is idle, with the blocking port at mux-yew as expected.
- The ring or LOOM_FABRIC is the most likely common element, but nothing I can see shows it is degraded.
- I had no traffic or error counters. So I can't tell whether the slowness is still happening.

**Other things I noticed:**
- mux-elm ETH-2-4-3 is labelled `fvi_er_03_loom_old` and is still up, next to Fernvault's live member port. It could be a leftover path.
- mux-ash ETH-2-4-2 has the generic label `LOOM` and is up. Check what it connects to.
- NetBox shows a bulk cable creation (#323–#328) by `admin` at about 08:21 UTC. That is after the ticket opened. It looks like documentation work, but confirm that.

**Next steps for you:**
1. Pull interface counters (errors, discards, utilisation) for the Glassmere and Fernvault LAG members and the ring ports, and compare them with Tallowmere's or another LOOM customer's.
2. Check LAG load balancing on mux-ash and mux-elm, and the West_Arc event history for protection switches this morning.
3. Check the two stray ports above.
4. Get the traffic direction and start time from the customers.
