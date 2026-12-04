<!-- cost_usd=0.452338 turns=39 duration_ms=69198 -->
## aaa-1 unreachable from HQ: still ongoing at 08:28:11Z

**Problem:** OSPF over the overlay hasn't re-formed since aaa-1 restarted after the power outage (telemetry gap about 08:26:47–08:27:12Z). HQ (172.16.1.0/24) and the aaa LAN (172.16.2.0/24) therefore have no overlay route to each other.

**What looks healthy:** aaa-1 is VRRP master, and FRR and keepalived are running. IKE is up, tunnel monitors show 0% loss and the ISP line probes succeed. That's why the gateway "looks fine".

**Evidence:**

| What | Before the restart | Since 08:27:17Z |
|---|---|---|
| aaa-1 to hq-1 (`gre1`) | Full | ExStart on aaa-1, Exchange on hq-1 |
| aaa-1 to aab-1 (`gre11`) | Full | ExStart on both ends |
| OSPF routes in aaa-1's forwarding table | 15 | 0 |
| OSPF routes in hq-1's kernel table | 13 | 9 |

**Likely cause (inferred, confidence about 0.7 overall):** aaa-1's tunnel interfaces probably came back with a smaller MTU than their peers. The ExStart/Exchange pattern fits that, but I couldn't read MTU values or the running config, and no log mentions MTU. The less likely alternative is that OSPF database packets are being lost on aaa-1's tunnels while hellos and probes still get through.

**Next steps:**
1. Compare `ip link show` and `show ip ospf interface` for `gre1` and `gre11` on aaa-1 with the matching interfaces on hq-1 and aab-1. Check `gre3` and `gre12` on aaa-1 too.
2. If the MTU differs, correct it and make it persist across reboots. `ip ospf mtu-ignore` is only a stopgap.
3. If the MTUs match, capture OSPF packets on both ends of `gre1`, run full-size don't-fragment pings, and check the WAN path and filtering.
4. Confirm the adjacencies reach Full and test access from 172.16.1.0/24.
5. Check aaa-2 for the same issue before relying on failover; it also restarted, at about 08:27:21Z.

**Not the cause, as far as I can tell:**
- The `ip ospf passive` lines on the tunnels in the intended config also appear on hq-1, which has working adjacencies.
- hq-2 has no OSPF neighbours, which looks like normal standby behaviour.
- All four HQ and aaa gateways also logged a daemon start around 08:26:00Z; check whether that was expected.
- Older aaa-1 warnings (full connection-tracking table, no free DHCP leases, disk usage, NTP offset) are worth separate follow-up.

I've submitted the diagnosis.
