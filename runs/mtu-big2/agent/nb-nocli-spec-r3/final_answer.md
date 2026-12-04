<!-- cost_usd=0.9686838 turns=39 duration_ms=72970 -->
**The problem is still ongoing at 14:40:29Z.** Large packets sent to site aaa are being dropped as they arrive on the WAN port (`eth2`, LINE-0031) of aaa-1, the active gateway. The most likely cause is that its MTU has dropped from 1500 to about 1400, while the other sites still send full-size tunnel packets. I submitted the diagnosis with confidence 0.92.

**Evidence**
- **Matching loss:** during a bax → aaa transfer (14:39:42–52), bax-1 sent about 3–4 Mbps into the tunnel and almost none of it came out at aaa-1. aaa-1 `eth2` counted about 3,025 inbound drops, matching the roughly 3,000 extra packets bax-1 sent.
- **Packet size change:** packets sent from aaa were 1476 bytes at 14:38:25–28. From 14:39:03 the TCP packets were 1376 bytes, exactly 100 less.
- **Symptoms fit:** pings and other small packets still get through. Uploads work because aaa-1 now sends smaller packets itself.
- **Onset:** between about 14:38:28 and 14:38:57. Drops were still appearing in the latest polls.

**Not confirmed:** I couldn't read the running MTU, so 1400 is inferred. NetBox still records 1500, and I found no log showing what changed it. aaa-1's services restarted at about 14:37:35–44, but I haven't shown that this caused it.

**Next steps**
1. On aaa-1, run `ip -d link show eth2` and check the GRE interfaces.
2. Restore `eth2` to 1500 (tunnels 1476) and make it persistent. If 1400 is required by the line, set matching tunnel MTUs (about 1376) on both ends, add TCP MSS clamping and update NetBox.
3. If the fix will be delayed, consider failing over to aaa-2, after checking its MTU and tunnel health.
4. Verify with a full-size ping with don't-fragment set and a bulk download to aaa, and check that the `eth2` drop counter stops rising.

**Separate issues to follow up**
- Tunnels to bag-2 and baj-2 went down from several sites, including aaa. There was also a batch of tunnel-down alerts at 14:39:32 involving the HQ and aab gateways.
- aaa-1's central config marks every GRE interface `ip ospf passive`. I didn't check this against the running config.
