<!-- cost_usd=0.9722502 turns=39 duration_ms=67924 -->
## Cause: MTU black hole on aaa-1's ISP line (ongoing)

**aaa-1 `eth2`** (LINE-0031) is running at **MTU 1400**, but inventory says 1500. The GRE tunnels are still at 1476, so full-size packets from HQ and other sites arrive as 1500 bytes and are dropped at aaa-1. Small packets still get through, so ping and OSPF look healthy.

**Evidence**
- `show interface` on aaa-1 shows `eth2` at MTU 1400.
- In one burst, bax-1 sent about 3,075 packets towards aaa, and aaa-1 `eth2` counted 3,025 receive drops. Essentially nothing reached the aaa LAN.
- Uploads from aaa reached about 21 Mbps, which matches the ticket.

**Onset:** probably about 14:38:29Z, based on an unexplained link-up event on `eth2`. Drops first show in the 14:38:57 sample. I found no log of the change or who made it.

**Status:** the MTU was still 1400 at 14:40:29Z, so I consider the problem still present.

## What to do
1. Check the change records, then restore `eth2` on aaa-1 to MTU 1500.
2. If the ISP confirms the line only supports 1400, set the tunnels using it to MTU 1376 on both ends and clamp TCP MSS to 1336.
3. Verify with a full-size don't-fragment ping from HQ and a real file download, and check that drops stop rising.
4. **Don't fail over to aaa-2 without checking it first.** It currently has no OSPF neighbours.

## Separate issues to follow up
- The central config for aaa-1 has `ip ospf passive` on the tunnel interfaces, but the running config doesn't. Reconcile this before any config push, or adjacencies could drop.
- The open tunnel-down alerts I reviewed involve secondary gateways and don't explain this symptom. I didn't investigate them further.
- aaa-1 also logged a full connection-tracking table (last at 14:37:03Z) and `/var/log` at 87%.

I've submitted the diagnosis with 0.95 confidence.
