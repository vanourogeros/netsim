<!-- cost_usd=1.9355980000000002 turns=74 duration_ms=154717 -->
## Finding: MTU black hole on the WAN side of aaa-1

**The problem is still ongoing** as of 14:40:29Z. `aaa-1` is the active gateway of hub site aaa. Its WAN path (`eth2`, LINE-0031) appears to pass only about 1400-byte packets, although NetBox records 1500. It started between about 14:38:32 and 14:38:51Z.

**Evidence**
- **Inbound data is lost:** `bax-1` sent about 3–4 Mbps toward `aaa-1` and almost none arrived on the tunnel. In the matching intervals, `aaa-1 eth2` dropped 1779 and 1246 received packets.
- **Transfers stall:** TCP transfers into aaa from the `bad` and `bau` sites stopped after the first burst.
- **Outbound adapts:** traffic leaving aaa shrank from 1476-byte to 1376-byte packets, which fits a 1400-byte WAN MTU.
- **No tunnel alarm for it:** small packets still get through, so OSPF and the tunnel monitors stay green.

This explains why only some users are affected: large transfers into or through `aaa-1` hang, while small requests and other site pairs work.

**What to do**
1. On `aaa-1`, check the running MTU with `ip -d link show eth2`, and find out what changed around 14:38:30–14:38:50.
2. Restore it to 1500 and clear cached path MTUs. If it already reads 1500, escalate to the ISP for LINE-0031.
3. Verify with a don't-fragment ping (1448-byte payload) from a spoke LAN to `172.16.2.10`. Also check that the `eth2` drop counter stops rising.
4. If a quick fix isn't possible, consider failing over to `aaa-2` after checking its WAN path. Temporary TCP MSS clamping is another option, though it won't help large UDP.

**Limits:** I couldn't read the running MTU, so the 1400 figure is inferred. I also can't tell whether the fault is on the interface itself or at the ISP's first hop. I put confidence at 0.88.

**Separate issues for follow-up**
- The secondary line on `aac-1` (`eth3`) is down.
- The WAN links on standby units `bag-2` and `baj-2` keep dropping briefly, and tunnels to `bak-2` are lossy.
- Several other tunnels involving standby units have been fully down since about 14:38.
- Core gateways restarted routing and failover services around 14:37:30–45, just before this fault. Please confirm that was planned.
- An ISP outage alert is still open on `eue-1`.

I submitted the diagnosis with these findings. Nothing on the network was changed.
