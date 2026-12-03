<!-- cost_usd=0.3326732 turns=22 duration_ms=33633 -->
Writing up the final answer now: the diagnosis (tunnel MTU mismatch on aaa-1) has been submitted and accepted.

**Status: ongoing** as of 13:57:51 UTC on 2026-11-30. Confidence is 0.95.

**Cause:** after the power outage, `aaa-1` came back with MTU 1400 on `gre1` (to `hq-1`) and `gre11` (to `aab-1`), while both peers use 1476. OSPF database exchange can't complete, so site aaa gets no routes.

**Evidence**
- `aaa-1` repeatedly logs "Neighbor … MTU 1476 is larger than … MTU 1400" for both tunnels.
- `aaa-1` is stuck in ExStart with both neighbors, and `hq-1` is stuck in Exchange with `aaa-1`.
- OSPF routes in `aaa-1`'s forwarding table dropped from 15 before the outage to 0.
- Probes from `host1` to `host2` were still at 100% loss at the last sample, while `host1` to `host3` and `host4` had no loss.
- The tunnel monitors and ISP line `LINE-0031` are up, which is probably why the gateway looks fine at a glance.

**Actions for the engineer on duty** (I made no changes)
1. Set MTU 1476 on `aaa-1` `gre1` and `gre11`, for example `ip link set dev gre1 mtu 1476`. Check `gre3` and `gre12` too.
2. Fix the boot-time or persisted interface settings so the correct MTU survives a reboot. The central FRR config doesn't show a 1400 setting, but I couldn't see where the value comes from.
3. Check the tunnel MTUs on `aaa-2`, which also restarted, before relying on it for failover.
4. Confirm the adjacencies reach Full, the OSPF routes return and `host1` to `host2` probes recover.

Avoid using `ip ospf mtu-ignore` as a permanent fix, since it only hides the mismatch.

**Not verified:** I couldn't observe the MTU on `gre3` and `gre12`, or on any of `aaa-2`'s tunnels.
