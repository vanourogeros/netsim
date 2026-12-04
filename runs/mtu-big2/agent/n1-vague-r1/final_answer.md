<!-- cost_usd=1.6584419 turns=51 duration_ms=115681 -->
**Cause:** the WAN interface on `aaa-1` (eth2, LINE-0031) is running at **MTU 1400**, but the inventory says 1500. `aaa-1` is the active gateway for site aaa (172.16.2.0/24). The problem is **still ongoing** as of 14:40:29 UTC, and appears to have started around **14:38:29**, when eth2 last came back up. I found no log showing who or what changed it.

**Why only some users are affected:** the tunnels over that line are still at MTU 1476, so full-size packets coming into site aaa get dropped. Pings, OSPF and tunnel monitoring use small packets, so everything looks healthy while large transfers hang.

**Evidence:**
- **Drops:** receive drops on `aaa-1` eth2 appear after the change and spike (1779 and 1246) right after a large transfer from site bax into site aaa.
- **Stalled transfers:** TCP transfers from sites bad and bau into aaa show a single full-size packet sample, then no more data.
- **Packet size:** data sent out of aaa dropped from 1476 to 1376 bytes after the change, and still flows.

**What to do:**
1. Set `aaa-1` eth2 back to MTU 1500 and make sure the setting persists. If the ISP really only supports 1400, lower the tunnel MTU to 1376 or less on both ends, clamp TCP MSS and update the inventory.
2. If you want to fail over to `aaa-2` first, check its WAN MTU and tunnels before doing so. I didn't check them.
3. Afterwards, test with a large don't-fragment ping and a bulk transfer into site aaa, and confirm the drops stop.
4. Find out what changed the interface.

**Separate issue, needs its own ticket:** several other tunnels are down or losing packets, mostly from `hq-2` and `aab-1` or towards standby gateways. `bag-2` also has intermittent loss on its ISP line. I didn't find the cause of the other tunnel failures, and no `aaa-1` tunnel is down.

I submitted the diagnosis with confidence 0.93.
