<!-- cost_usd=0.1800504 turns=28 duration_ms=41442 -->
I couldn't find the cause, and I'm not confident about the diagnosis (0.2). I've submitted it on that basis.

**What the two universities share:** Glassmere (GMU) and Fernvault (FVI) are both on the LOOM_FABRIC service. That's an ELAN on VLAN 2248, carried over the West_Arc G.8032 ring (ash → ivy → yew → elm). A third customer, TSU, is on the same service.

**What looks healthy:**
- The ring is idle, and the one blocking port is the expected RPL owner on mux-yew.
- Both customer link bundles (LAGs) are up, and both member ports in each are up.
- The EVC and all four ring links are up.

**What I couldn't check:** I had no performance telemetry (errors, utilisation, latency), so I can't say whether the slowness is still happening. A congested ring segment or a loop or flooding in VLAN 2248 would fit the symptoms. I couldn't test either.

**Other finding:** NetBox cables #307–#310 and the mux-ivy and mux-yew devices and sites were all created at 16:31, the same minute the ticket opened. This looks like inventory loading, not a physical change.

**Next steps for you:**
1. Pull port counters on the ring links and on the GMU and FVI bundle members.
2. Look for a storm, MAC flapping or R-APS events in VLAN 2248.
3. Check whether TSU is also affected.
4. Ask the universities whether the slowness is between themselves or toward the internet.
