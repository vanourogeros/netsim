<!-- cost_usd=0.7605176 turns=59 duration_ms=82187 -->
## Site aaa is still cut off (as of 14:24:26 UTC)

**Impact:** probes between `aaa` (172.16.2.0/24) and other sites show 100% loss. Probes from `hq` and `aab` to the other sites are clean apart from one lost packet. This fits the customer's "not everyone".

**Timeline**
| Time (UTC) | Event |
|---|---|
| ~14:23:06 | `aaa-1`, the active gateway, drops out and `host2` probes start failing. |
| ~14:23:26 | `aaa-1` restarts and becomes VRRP master again. |
| ~14:23:36 | The standby, `aaa-2`, also restarts after a telemetry gap, so it never took over. |
| 14:23:32 onwards | `aaa-1` OSPF to `hq-1` and `aab-1` is stuck in ExStart. |

**Cause of the ongoing outage:** since the restart, the GRE tunnels on `aaa-1` (gre1, gre3, gre11, gre12) have MTU **1400**, while peers use **1476**. OSPF logs the mismatch continuously and `aaa-1` learns no remote routes. Its ISP line and tunnel monitors show up, and VRRP stays master on `aaa-1`.

**Trigger:** both `aaa` gateways restarted. A shared power or site event is likely, but the logs don't show why.

**What to do**
1. Set the `aaa-1` tunnel MTU back to 1476, then check that OSPF reaches Full and `host2` probes recover.
2. Fix wherever the 1400 value comes from at boot, so it doesn't return after the next reboot.
3. If that's slow, fail over to `aaa-2`, whose tunnels are at 1476. Confirm it enables OSPF on them when it becomes master.
4. Ask the customer or site contact about power or other activity at `aaa` around 14:23.

**Separate issues, with no user impact seen**
- The WAN line on `hq-2` (LINE-0021) dropped twice, around 14:22:55–14:23:10 and 14:24:05–14:24:15. `hq-2` is the standby HQ gateway, so raise this with the ISP.
- The `hq-2` tunnels to `baf-1` (gre36) and `bah-2` (gre44) have been down since about 14:22:30. I didn't find the cause.

I submitted the diagnosis as **ongoing**, with confidence 0.9. The telemetry only goes back a few minutes, so I can't say how these devices behaved before about 14:22.
