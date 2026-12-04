<!-- cost_usd=0.8800665 turns=59 duration_ms=102391 -->
**Site aaa is cut off from the internal network, and the fault was still present at 10:53:07 UTC.**

**What happened (2026-12-04, UTC)**

| Time | Event |
|---|---|
| ~10:51:46 | Both aaa gateways, `aaa-1` and `aaa-2`, went down and rebooted (confirmed by uptime resets). |
| 10:51:50 | `hq-1` and `aab-1` each lost 22 OSPF routes. |
| 10:52:06–12 | `aaa-1` came back and became VRRP master for 172.16.2.0/24. |
| 10:52:16 | `aaa-2` came back and stayed backup. |
| Since then | All 26 OSPF adjacencies on `aaa-1` are stuck in ExStart, and it has no OSPF routes in its forwarding table (219 before). |

Users at aaa can't reach internal applications at other sites, and other sites can't reach anything on the aaa LAN. Tunnels and the ISP line on `aaa-1` show as up, so those checks alone won't reveal the fault.

**Likely cause (about 0.75 confidence overall):** `aaa-1` probably came back with a lower GRE tunnel MTU than its neighbours. The adjacency states on `aaa-1`, `hq-1` and `aab-1` fit that pattern, but I couldn't read the running MTU. Why both gateways rebooted is unknown.

**Next steps**
1. Compare the running tunnel MTU and OSPF interface settings on `aaa-1` with the matching ends on `hq-1`, `aab-1` and `baa-1`.
2. Correct the MTU and make it persist across reboots. `ip ospf mtu-ignore` is only a temporary workaround.
3. If that takes too long, consider failing over to `aaa-2`, after checking its MTU too.
4. Confirm recovery: adjacencies reach Full, route counts return (about 219 on `aaa-1`, 217 on `hq-1`), and 172.16.2.10 is reachable from other sites.
5. Investigate the double reboot (power, hypervisor or maintenance records).

**Check with the customer:** confirm that the affected users and applications involve site aaa. The ticket says "since a while", but the evidence for this fault starts only about 70 seconds before it was opened.

The other widespread warnings (route consistency, full connection-tracking tables, DHCP exhaustion, time offset and disk usage) I did not tie to this ticket; some may need their own. I've submitted the diagnosis.
