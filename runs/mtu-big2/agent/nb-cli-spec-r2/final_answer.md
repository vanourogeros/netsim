<!-- cost_usd=0.8702223 turns=32 duration_ms=53301 -->
## Ticket summary: downloads to site aaa hang

**Cause:** the WAN interface on `aaa-1` (`eth2`, LINE-0031) is running at **MTU 1400**. NetBox records 1500, and `aaa-2 eth2` runs at 1500. The GRE tunnels are still at MTU 1476, so full-size inbound tunnel packets don't fit and are dropped. Ping and small transfers get through, and uploads from aaa work.

**Status: still ongoing** at 14:40:29Z.

**Evidence:**
- Live `show interface` on `aaa-1` shows `eth2` at MTU 1400.
- `eth2` receive drops start at 14:38:57, with bursts of 1779 and 1246 around 14:39:50, and were still occurring in the latest samples.
- Sampled flows show bulk traffic leaving aaa, but only isolated full-size data packets heading in. This fits stalled downloads, though sampling is only 1 in 100.

**Onset:** roughly 14:38:30–14:38:55Z. I inferred this from interface events and drop counters. Nothing I found records who or what changed the MTU.

**Next steps:**
1. Set `aaa-1 eth2` back to MTU 1500 and make it persistent.
2. Verify with a full-size, don't-fragment ping from HQ (1476-byte IP packet) and a real download. Check that the drops stop.
3. Find the change that set it to 1400. If the ISP actually requires 1400, lower the tunnel MTU on both ends instead, add MSS clamping and update NetBox.
4. If the fix is delayed, consider failing over to `aaa-2`. First confirm it would take over routing for 172.16.2.0/24, because it didn't appear in `hq-1`'s routing table.

**Not verified:** I couldn't run an end-to-end ping or packet capture, and I didn't check the WAN MTU on the HQ gateways.

**Follow up separately:** tunnels to `bag-2` and `baj-2` are down from several sites, including aaa and HQ. `aaa-1` also had a recent FRR restart and VRRP role changes, and logs occasional full connection-tracking tables. I haven't linked any of these to this ticket.

I submitted the diagnosis with confidence 0.95.
