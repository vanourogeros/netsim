<!-- cost_usd=0.6589343 turns=45 duration_ms=53890 -->
## Site aaa is still unreachable (ongoing)

**Root cause:** after the power outage, `aaa-1` came back with **MTU 1400 on all its GRE tunnels** (`gre1`, `gre3`, `gre11`, `gre12`). The peers use 1476, so OSPF can't complete the database exchange.

**Evidence**
- `aaa-1` is stuck in ExStart with `hq-1` and `aab-1`, and `hq-1` shows the neighbor in Exchange.
- It logs `Neighbor MTU 1476 is larger than [gre1] MTU 1400` every few seconds.
- `aaa-1` has no OSPF routes to remote sites.
- Before it restarted (about 14:23:26Z), it reached Full with both `hq-1` and `aab-1`.
- Probes from all other sites to `host2` show 100% loss in the latest minute. HQ to the other sites shows none.

**Why the gateway looks fine:** `aaa-1` is VRRP master, its ISP line probes are up, and its tunnels currently show up. The fault only shows in the interface MTU and OSPF state.

**`aaa-2`:** it also restarted and is VRRP backup. It has no OSPF neighbors because its tunnels are passive, as on the other standby gateways I checked (`hq-2`, `aab-2`). I don't consider that a fault. The central config also lists the active gateways' tunnels as passive, so don't push it to `aaa-1` as a repair.

## What to do
1. Set MTU 1476 on the four tunnels on `aaa-1`, for example `ip link set dev gre1 mtu 1476`.
2. Make the setting persistent in the boot-time tunnel provisioning. I suspect that's where the 1400 comes from, but I couldn't see the boot scripts.
3. Confirm that OSPF reaches Full, `hq-1` learns 172.16.2.0/24, and `host1` can reach `host2` again.
4. If the fix is delayed, consider a controlled failover to `aaa-2`, whose tunnels are at 1476. First confirm that it enables OSPF on them when it becomes master.

**Separate follow-up:** `hq-2`'s tunnel monitor shows short drops to many sites at once, and some tunnels stay down (including `t16`, `t36`, `t44`, `t107` and `t109`). I didn't investigate these, and they don't explain this ticket.

I submitted the diagnosis as an MTU mismatch on `aaa-1`, status ongoing, confidence 0.95. I made no changes to any device.
