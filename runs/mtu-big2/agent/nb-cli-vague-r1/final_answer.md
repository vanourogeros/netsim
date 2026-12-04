<!-- cost_usd=1.9155333 turns=59 duration_ms=142146 -->
I've submitted the diagnosis (confidence 0.93). **The WAN interface on hub gateway `aaa-1` has the wrong MTU, and the problem was still present at 14:40:29Z.**

**Cause:** `aaa-1` `eth2` (line LINE-0031) is running at MTU 1400, while NetBox records 1500. Its GRE tunnels are still at 1476, so large packets coming in over the WAN towards site `aaa` (172.16.2.0/24) are dropped. Small packets, pings, OSPF and tunnel probes still get through, so monitoring shows nothing comparable for `aaa`. That fits "some applications hang for some users".

**Evidence:**
- **Timing:** `eth2` shows an extra link-up at 14:38:29Z, which I take to be when the change was made. I found no log saying who made it.
- **Drops:** inbound drops on `eth2` start by 14:38:57 and peak at 1,779 in one interval during a large UDP transfer from `bax` to `aaa`. They were still occurring in the latest samples.
- **Stalled transfers:** TCP sessions from `bad` and `bau` into `aaa` show only one full-size packet in the sampled flows. Sampling is 1 in 100 and I couldn't run test pings, so the hang itself is inferred.

**What to do:**
1. Confirm the change wasn't deliberate (change owner or ISP), then set `aaa-1` `eth2` back to MTU 1500.
2. If the line really only supports 1400, lower the tunnel MTU at both ends to 1376 or less, clamp TCP MSS and update NetBox.
3. If neither can be done quickly, consider failing over to `aaa-2`, after checking its MTU and tunnels.
4. Verify with full-size, don't-fragment pings into `aaa`, check that the drops stop, and ask the customer to retest.

**Separate follow-ups, probably not this ticket:**
- Several hub-to-spoke tunnels have been fully down since about 14:38:02.
- Tunnels to `bag-2` and `baj-2` are flapping, and `hq-1` to `bak-2` has intermittent loss.
- The central config for `hq-1` has `ip ospf passive` on its GRE interfaces, but the running config doesn't. Check this before any config push, as applying it could drop OSPF neighbours.
