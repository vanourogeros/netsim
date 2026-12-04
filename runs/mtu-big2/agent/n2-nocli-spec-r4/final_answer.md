<!-- cost_usd=0.8029510000000001 turns=36 duration_ms=73313 -->
## Cause: large packets dropped at aaa-1's WAN port (MTU black hole)

**The problem is still ongoing** as of 14:40:29Z: aaa-1 `eth2` was still dropping inbound packets in the latest polls.

**Where:** aaa-1 `eth2` (LINE-0031, 198.18.3.2), on the active gateway for site aaa. It appears to be running at an MTU of about 1400, while inventory says 1500. Full-size tunnel packets from other sites are dropped as they arrive, so large downloads stall while ping, small transfers and uploads still work.

**Since:** between about 14:38:30 and 14:38:57Z.

**Evidence**
- **Drops match a test stream:** bax sent about 3,000 large UDP packets toward aaa, and aaa-1 `eth2` counted 3,025 `rx_dropped` in the same window.
- **aaa's own packets shrank:** they were 1476 bytes at 14:38:28 and 1376 from 14:39:03. With 24 bytes of tunnel overhead, that points to a 1400 limit.
- **Downloads stall:** sampled TCP transfers from bad and bau toward aaa show a full-size packet and no sustained data afterwards. Sampling is 1 in 100, so this is weaker evidence.

**Not verified:** I couldn't read the running MTU, and no log shows it being changed. The 1400 value and the local-interface cause are inferred. I put confidence at about 0.92.

## What to do
1. On aaa-1, run `ip link show eth2` and check the tunnel interfaces too. If `eth2` is below 1500, restore it and make the setting persistent.
2. Find what changed it around 14:38.
3. If `eth2` already reads 1500, raise it with the ISP for LINE-0031 and test the path with don't-fragment pings.
4. Verify with a 1476-byte don't-fragment ping from HQ to 172.16.2.10 and a large download. `rx_dropped` should stop rising.
5. If the fix is delayed, move traffic to aaa-2. Also drain or cost out aaa-1's tunnels, because a VRRP failover alone may not move return traffic.

## Seen but not linked to this ticket
- Tunnels to bag-2 and baj-2 are down, including from both aaa gateways. Those two remote devices need a separate check.
- There were FRR and keepalived restarts at aaa around 14:37, and HA role alerts across many sites, since cancelled.
- The aaa gateways also log full connection-tracking tables, DHCP "no free leases", high `/var/log` usage and ISP probe losses.

I submitted the diagnosis; nothing on the network was changed.
