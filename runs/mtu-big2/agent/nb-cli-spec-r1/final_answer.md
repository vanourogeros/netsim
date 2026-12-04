<!-- cost_usd=0.7266911 turns=25 duration_ms=50415 -->
## Ticket: file transfers to site aaa hang

**Cause:** the WAN interface on the active gateway, **aaa-1 eth2** (LINE-0031), is running at **MTU 1400**. NetBox records 1500, and the standby aaa-2 has 1500. The GRE tunnels are still at 1476, so full-size packets coming into aaa are too big and get dropped.

**Still ongoing** as of 14:40:29Z. I submitted the diagnosis with 0.93 confidence.

**Evidence**
- aaa-1 eth2 shows no receive errors, but receive drops start in the 14:38:57 sample and were still rising at 14:40:27. There were bursts of 1779 and 1246 drops around 14:39:47–52.
- This fits the symptoms: ping and small requests get through, large inbound transfers stall, and uploads from aaa work.
- Onset is about 14:38:50Z, based on the first drops. No log records the MTU change, so I don't know who or what made it. eth2 has a link-up at 14:38:29 that may be related.
- I couldn't run a don't-fragment ping or packet capture, and didn't check the ISP side. That senders get no usable path-MTU signal is my inference.

**What to do**
1. Check change records or ask the provider whether 1400 was intentional. If not, set aaa-1 eth2 back to 1500.
2. If the line really only supports 1400, lower the tunnel MTU to 1376 or less on both ends of every LINE-0031 tunnel, clamp TCP MSS and update NetBox.
3. Verify with a 1476-byte don't-fragment ping from HQ to 172.16.2.10 and a test file copy, and confirm the drops stop.
4. If the fix will be delayed, consider failing over to aaa-2. Inbound traffic also has to be steered off aaa-1's tunnels, for example with OSPF cost.

**Separate issues to follow up**
- **Config risk:** aaa-1's central config has `ip ospf passive` on the GRE interfaces, but the running config doesn't. Don't push it without review, as it could drop the OSPF adjacencies.
- **Tunnel alerts:** tunnels to baj-2, bag-2 and other spokes are also alerting from HQ and aab, so they look unrelated to this ticket.
