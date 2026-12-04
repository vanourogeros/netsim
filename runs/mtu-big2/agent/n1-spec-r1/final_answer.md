<!-- cost_usd=0.7606707 turns=30 duration_ms=51856 -->
**Cause:** the WAN interface `eth2` on `aaa-1` (LINE-0031) is at **MTU 1400**. Inventory says 1500, and `aaa-2`'s `eth2` runs at 1500. The problem was **still present at 14:40:29Z**.

**Why it matches the ticket**
- `aaa-1` is the VRRP master, and `hq-1` routes the aaa LAN through it.
- The GRE tunnels are still at MTU 1476, so remote sites send packets of up to 1500 bytes on the WAN. `aaa-1` loses anything over 1400, which is roughly any inner packet above 1376 bytes.
- Pings and ACKs are small enough to pass, and uploads from aaa are moving. Large downloads stall.
- Receive drops on `eth2` spiked (1779 and 1246 per poll) around 14:39:47–52Z. That coincides with a stream of 1476-byte UDP packets from site bax to a host at aaa.

**Onset:** about 14:38:30–14:38:57Z. This is inferred from the last link-up on `eth2` and the first receive drops. I found nothing that records the MTU change or who made it.

**What to do**
1. Restore MTU 1500 on `aaa-1` `eth2`, after checking that nobody lowered it on purpose or because the ISP requires it.
2. Verify with a large don't-fragment ping and a real file download from HQ, and check that the drops stop.
3. If the circuit really only supports 1400, set the tunnel MTU to 1376 on both ends of every tunnel on that line, clamp TCP MSS to about 1336, and update inventory.
4. If you need a workaround through `aaa-2`, a VRRP failover alone won't move inbound traffic. You also need to raise OSPF costs on or drain `aaa-1`'s tunnels.
5. Add an alert for interface MTU differing from inventory.

**Check separately (not shown to be related)**
- Tunnels to `baj-2` and `bag-2` are down from several sites, including aaa.
- There was a wider batch of tunnel-down alerts at 14:39:32Z.
- `aaa-1` logged one "conntrack table full" message, and `/var/log` is at 87%.

I submitted the diagnosis with confidence 0.95. I made no changes to any device.
