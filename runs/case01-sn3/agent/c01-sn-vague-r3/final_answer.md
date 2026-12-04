<!-- cost_usd=0.7729465 turns=52 duration_ms=72043 -->
**The problem is still ongoing: site aaa (172.16.2.0/24) is cut off from the rest of the network.** Probes to and from its test host show 100% loss.

**Cause**
1. Both aaa gateways went down at about 14:23:05Z. `aaa-1` restarted at 14:23:26 and `aaa-2` at 14:23:36. A site power or platform event is my inference; I haven't confirmed it.
2. `aaa-1` came back with **MTU 1400 on all its GRE tunnels**, while its peers use 1476. OSPF to `hq-1` and `aab-1` is stuck in ExStart/Exchange, and the logs report the mismatch explicitly.
3. `aaa-1` is still VRRP master, so `aaa-2` doesn't take over, even though `aaa-1` has no working overlay routes.

**What to do now**
1. Set `gre1`, `gre3`, `gre11` and `gre12` on `aaa-1` back to MTU 1476, and make the change persist across restarts.
2. Confirm OSPF reaches Full and probes to 172.16.2.10 recover.
3. If the MTU can't be fixed quickly, fail VRRP over to `aaa-2`. Its tunnels have the correct MTU, but check that they become active and form adjacencies.
4. Find out why both gateways restarted together, and where the 1400 value comes from. It doesn't appear in the FRR configuration.

**Separate issues**
- **`hq-2` ISP line (LINE-0021):** it has flapped twice, at about 14:22:55–14:23:07 and 14:24:05–14:24:15. It is up now. `hq-2` is the standby HQ gateway and this didn't cause the aaa outage, but raise it with the ISP.
- **Other tunnels:** `bah-2` to `hq-1`, `hq-2` and `bae-2`, and `baf-1` to `hq-2`, have been down since about 14:22:30. I didn't investigate why.

**Limits:** telemetry only goes back to about 14:22Z, so I can't tell whether anything was wrong before then, although the ticket says "since a while". Apart from site aaa, the sources I sampled in the latest probes showed essentially no loss. I've submitted the diagnosis with confidence 0.9 and changed nothing on the network.
