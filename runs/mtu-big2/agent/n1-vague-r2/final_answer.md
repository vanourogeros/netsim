<!-- cost_usd=1.6302293 turns=74 duration_ms=164968 -->
## Cause: `aaa-1` WAN MTU is 1400 instead of 1500

**The problem was still present at 14:40:29Z.** `eth2` on `aaa-1` (active gateway for site aaa, `172.16.2.0/24`, LINE-0031) is running at MTU 1400, while inventory says 1500. My confidence is about 0.92.

**Why only some users notice:** the tunnels are still set to MTU 1476, so peers send underlay packets larger than `aaa-1` can accept. Small packets get through, so OSPF, tunnel probes and TCP handshakes look healthy. Full-size data headed for site aaa is dropped, and those applications hang.

**Since about 14:38:30Z:**
- `eth2` last came up at 14:38:29, and receive drops first show in the 14:38:57 sample.
- Drop bursts of 1779 and 1246 packets line up with a full-size UDP stream from site `bax` into site aaa. The estimated packet count matches closely.
- TCP transfers from sites `bad` and `bau` into `172.16.2.10` show a single full-size packet in the sampled flows and no sustained transfer.
- Outbound traffic from site aaa shrank to about 1376 bytes, which fits a 1400-byte line.

## What to do
1. Restore MTU 1500 on `aaa-1` `eth2`. If 1400 is a real ISP limit, instead lower the MTU on both ends of the tunnels to `aaa-1` to 1376 or less and clamp TCP MSS.
2. Verify with large don't-fragment pings toward `172.16.2.10`, check that the drops stop, and ask users to retest.
3. Find out what changed the interface. I saw no log entry recording it.
4. Check the MTU on `aaa-2` before relying on failover.
5. Add monitoring for MTU drift against inventory, plus a large-packet tunnel probe.

## Limits
- The ticket names no site, so I linked it to this fault by symptom and timing.
- I didn't check the MTU on every gateway.
- Some large query results (the full device list, a global log query and a global flow query) couldn't be read, so I used narrower queries.

## Separate issues (not the cause of this ticket)
- The secondary-line tunnels from `aac-1` to both HQ gateways have been down since at least 12:00Z.
- Several tunnels involving standby gateways are down or flapping, which weakens failover.
- There are also "connection table full" and "no free DHCP leases" messages on some gateways, and an open ISP outage on `eue-1`.

I've submitted the diagnosis.
