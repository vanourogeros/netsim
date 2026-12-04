<!-- cost_usd=1.9383824 turns=67 duration_ms=151586 -->
**The fault is still present as of 14:40:29 UTC: `aaa-1` WAN interface `eth2` is running at MTU 1400, but it should be 1500** (site aaa, 172.16.2.0/24, line LINE-0031). I'm fairly confident this is the cause (0.93).

**Why only some users are affected**
- The tunnels on `aaa-1` are still at MTU 1476, so full-size packets arriving over the WAN are dropped.
- Small packets such as pings, OSPF and tunnel probes still get through, so tunnels and routing look healthy.
- Large transfers **into** site aaa stall. Transfers out of the site adapted to smaller packets and still run normally.

**Evidence**
- Receive drops on `aaa-1` `eth2` first appear at 14:38:57. A burst of about 3,000 drops matches the size of a large UDP stream from 172.16.28.10 to 172.16.2.10.
- TCP flows into 172.16.2.10 from 172.16.8.10 and 172.16.25.10 show a single sampled full-size packet and no progress.
- Outbound packets from that host shrank from 1476 to 1376 bytes or less after about 14:38:29. That start time is inferred from an `eth2` link-up event; no log records the MTU change or who made it.

**What to do**
1. Restore MTU 1500 on `aaa-1` `eth2`.
2. Find out what changed it. If the line really only supports 1400, lower the tunnel MTU to 1376 on both ends and clamp TCP MSS.
3. If a fix will take a while, consider failing over to `aaa-2`, after checking its WAN MTU and that its routing comes up.
4. Verify with large don't-fragment pings and a download into site aaa, and check that the drops stop.
5. Ask the customer to confirm that the affected users are at site aaa or use services hosted there. The ticket doesn't name a site.

**Separate issues, not linked to this ticket**
- `hq-1` tunnels to `bab-2`, `bai-2`, `baq-2` and the `aac-1` secondary line show 100% loss.
- Tunnels to `bag-2`, `baj-2` and `bak-2` are flapping or lossy.
- `eue-1` has an open ISP outage, and `heh-1` reports all IPsec tunnels down.

I submitted the diagnosis with these findings. I made no changes, and I didn't check the running MTU on every other router.
