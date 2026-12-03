<!-- cost_usd=0.44382439999999995 turns=49 duration_ms=56915 -->
## Diagnosis: site aaa is still unreachable (confidence 0.95)

**Cause: a tunnel MTU mismatch on `aaa-1` after the power-cycle.**
- `aaa-1` restarted at about 14:32:35 UTC. Its tunnels `gre1`, `gre3`, `gre11` and `gre12` now have **MTU 1400**, while its peers use **1476**.
- OSPF to `hq-1` and `aab-1` is stuck in ExStart/Exchange, and `aaa-1` keeps logging the MTU mismatch. Both adjacencies were Full before the outage.
- `hq-1` therefore has no route to 172.16.2.0/24, and `aaa-1` has no OSPF routes to the other sites.
- Pings from `host1` (HQ) to `host2` (aaa) showed 100% loss from about 14:32:20 up to the last sample at 14:33:34.
- The gateway looks fine at a glance because its daemons, interfaces and VRRP master role are all up, and its ISP line probes pass.

## Actions
1. Set MTU 1476 on those four tunnels on `aaa-1`, for example `ip link set dev gre1 mtu 1476`.
2. Find where the 1400 comes from in the boot or tunnel provisioning and fix it there, or it may return at the next reboot.
3. Confirm OSPF reaches Full, `hq-1` learns 172.16.2.0/24, and 172.16.1.0/24 can reach 172.16.2.10.
4. If the fix is delayed, consider a controlled VRRP failover to `aaa-2`, whose tunnels are at 1476. Check that its OSPF becomes active once it is master. `ip ospf mtu-ignore` is only a stopgap.

## Other observations
- **`aaa-2` passive tunnels:** it also restarted, and its tunnels are OSPF passive. Other standby gateways look the same and the stored config has it too, so I infer this is normal standby behaviour.
- **`hq-2` WAN line (LINE-0021):** `eth2` dropped at about 14:32:10–14:32:25 and again at about 14:33:20–14:33:30. `hq-2` is the standby, so this isn't causing the ticket, but it reduces HQ redundancy and deserves its own ticket.

I made no changes to any device, and I've submitted the diagnosis as **ongoing**.
