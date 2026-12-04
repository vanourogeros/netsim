<!-- cost_usd=0.7913848 turns=38 duration_ms=74321 -->
**The most likely cause is an MTU black hole on aaa-1 eth2, the WAN link of the active gateway at aaa (LINE-0031), and it is still ongoing.** I'm fairly confident (about 0.85), but I inferred this from telemetry and couldn't read the interface MTU directly.

**Onset:** about 14:38:30–14:38:55 UTC.

**Evidence**
- **Inbound drops:** aaa-1 eth2 had no receive drops from 14:37:47, when its counters begin, until about 14:38:52. Drops then appear and peak at 1779 per 5 s during a large transfer from site bax. They were still occurring at 14:40:27.
- **Packet sizes:** large packets sent from the aaa test host shrank from 1476 bytes (up to 14:38:28) to about 1376 (from 14:39:03). That points to a WAN MTU of about 1400 instead of the 1500 recorded in NetBox.
- **Why only downloads hang:** the aaa side adapted to the smaller size, so uploads work. Remote sites still send full-size packets, which get dropped. Ping and other small traffic fit.

**What to do**
1. On aaa-1, run `ip link show eth2`, check the GRE interface MTUs, and look for a change made around 14:38.
2. If eth2 is below 1500, restore it to 1500. Then confirm with a full-size don't-fragment ping to 172.16.2.10 and a large download, and check that the drop counter stops rising.
3. If eth2 already reads 1500, test the path MTU on LINE-0031 and escalate to the ISP. In the meantime, set the tunnel MTU to 1376 at both ends and clamp TCP MSS.
4. If aaa-1 can't be fixed quickly, consider failing over to aaa-2, but first check that full-size packets get through on its line.

**Limits:** I had no live command access, there is no MTU metric, and I found no log entry recording a change.

**Separate from this ticket, as far as I can tell:**
- Tunnels to baj-2 and bag-2 dropped around 14:40, and a batch of other HQ and aab tunnels dropped at 14:39:32.
- eue-1 has an open ISP outage.
- Services restarted on aaa-1, aaa-2 and hq-1 around 14:37:30–14:37:45, before the problem began. Their startup logs show a flow collector address (192.168.250.1) that differs from the one in other exporter logs (10.250.0.1), which is worth checking.

I've submitted the diagnosis.
