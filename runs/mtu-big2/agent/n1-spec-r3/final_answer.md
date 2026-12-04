<!-- cost_usd=1.0572319 turns=42 duration_ms=67297 -->
## Cause: aaa-1's WAN interface has the wrong MTU

**The problem is still ongoing** as of 14:40:29Z. I submitted the diagnosis with 0.95 confidence.

`eth2` on aaa-1 (LINE-0031), the current VRRP master for site aaa, is running at **MTU 1400**, but the inventory says 1500. `eth2` on aaa-2 and hq-1 is 1500, and aaa-1's GRE tunnels are still at 1476. Large packets coming into aaa are therefore dropped without the sender being told to shrink them. That fits the ticket: ping and small transfers work, uploads are fine, and downloads hang.

**Evidence**
- Receive drops on aaa-1 `eth2` start in the 14:38:57 poll, with no receive errors.
- Bursts of 1779 and 1246 drops line up with a stream of 1476-byte packets from site bax into aaa (about 3000 packets, estimated from sampled flows).
- Drops were still occurring in the latest polls.
- OSPF neighbours on aaa-1 are up and its line probes answer, so this isn't a routing or line-down fault.

The onset is about 14:38:30–14:38:57Z. I found no log entry showing who or what changed the MTU.

## What to do
1. **Fix the MTU:** set aaa-1 `eth2` back to 1500, including in whatever persistent or provisioning config sets it.
2. **Verify:** send large don't-fragment pings from HQ, copy a file into aaa, and check that the drop counter stops rising.
3. **If the fix is delayed:** consider failing over to aaa-2. First check that it forms OSPF neighbours as master (it has none now), and note that its line has logged brownouts.
4. **If the line really only supports 1400:** confirm with the ISP, then lower the tunnel MTU to 1376 and clamp TCP MSS at both ends.
5. **Follow up:** find the source of the change and add monitoring for MTU differences from the inventory.

## Needs separate follow-up
- Many WAN tunnel-down alerts opened between 14:39:32 and 14:40:07, including aaa's tunnels to bag-2 and baj-2.
- The ISP outage on eue-1 `eth2` is still open.
- Logs on the aaa gateways also show occasional full connection-tracking tables, and `/var/log` is over 80% full.

I made no changes to any device.
