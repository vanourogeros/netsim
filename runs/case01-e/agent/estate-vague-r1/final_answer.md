<!-- cost_usd=0.6017949 turns=49 duration_ms=90383 -->
I've just submitted the diagnosis and I'm now writing your summary.

## Summary: applications at site `aaa` unreachable

**Status:** the problem was **still ongoing** at 08:28:11 UTC. Only about a minute of data exists since the gateways came back.

**Where:** site `aaa` (LAN 172.16.2.0/24), on its active gateway `aaa-1`. The ticket named no sites, so I identified `aaa` from the telemetry.

| Time (UTC) | What happened |
|---|---|
| 08:26:12–08:26:47 | Healthy: `aaa-1` had its OSPF neighbors fully up and was carrying traffic |
| ~08:26:47–52 | `aaa` went dark: telemetry gap on `aaa-1`, and `hq-1` lost its tunnels to both `aaa` gateways |
| 08:27:11 / 08:27:21 | Routing and VRRP restarted on `aaa-1`, then `aaa-2`; no log shows why |
| 08:27:17 onwards | `aaa-1`'s adjacencies to `hq-1` and `aab-1` are stuck in ExStart/Exchange, and it installs no OSPF routes |

**Likely cause (about 65% confidence):** a **tunnel MTU mismatch** after the restart, with `aaa-1`'s MTU lower than its peers'. This is inferred from the pattern of neighbor states. I had no running config, MTU readings or OSPF debug logs. The `aaa-1` ISP line probes are fine, and its tunnels show up with 0% loss.

**What to do next**
1. Compare the MTU on `aaa-1` `gre1` and `gre11` with `hq-1` `gre1` and `aab-1` `gre11` (`ip link show`, `show ip ospf interface`).
2. If they differ, restore the intended value and make it persist across reboots. Then check that the neighbors reach Full and that hosts at other sites can reach 172.16.2.10.
3. If they match, capture the OSPF database exchange on `gre1` at both ends and check the firewall rules on `aaa-1`.
4. Don't rely on failing over to `aaa-2` until you've checked it. It restarted too, and as standby it has no adjacencies to show it works.
5. Find out why both gateways restarted, and check that with the customer, who says nothing was changed.

**Separate issue:** the secondary tunnel `t15` from `hq-1` to `aac-1` has been down since at least 08:26:02, so `aac` lacks that backup path. I found nothing linking the other fleet-wide log warnings to this ticket.
