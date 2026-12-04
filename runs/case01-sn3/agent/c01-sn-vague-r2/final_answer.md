<!-- cost_usd=0.7759543 turns=46 duration_ms=63049 -->
## Site aaa is cut off, and the problem is still ongoing

**Impact:** users at site `aaa` (172.16.2.0/24) can't reach other sites, and other sites can't reach them. Probes between `host1` and `host2` show 100% loss in both directions up to now. Probes between `host1` and the other sites are clean since 14:23:30.

**What happened (UTC)**

| Time | Event |
|---|---|
| ~14:23:05 | Both `aaa-1` and `aaa-2` went dark. `hq-1` and `aab-1` dropped their adjacencies to `aaa-1` at 14:23:13. |
| ~14:23:27 | `aaa-1` came back with all services restarting. |
| 14:23:30 | `aaa-1` took VRRP master again. |
| 14:23:32 onward | OSPF on `aaa-1` has been stuck since, with repeated MTU mismatch warnings. |
| ~14:23:37 | `aaa-2` came back, as VRRP backup. |

**Cause**
- **Why it's still broken:** `aaa-1` has MTU **1400** on `gre1`, `gre3`, `gre11` and `gre12`, while its peers use **1476**. OSPF to `hq-1` and `aab-1` can't complete, so `aaa-1` has no routes to other sites. It is still the LAN gateway, so the site's traffic has nowhere to go.
- **Trigger:** both gateways restarted at about the same time, so there was no failover during that window. I infer a power or host event at the site, but nothing I saw confirms it. Adjacencies were Full before the restart, so the 1400 value appears to have taken effect with it. The central config doesn't specify a tunnel MTU.

**What to do**
1. Set the MTU on those four `aaa-1` tunnels to 1476. Check that OSPF reaches Full and that `host2` probes recover.
2. Fix the saved or boot-time setting so 1400 doesn't return at the next reboot.
3. If you can't fix it right away, move VRRP master to `aaa-2`, whose tunnels are at 1476. Then confirm it forms OSPF adjacencies and traffic recovers.
4. Find out why both gateways restarted (site power, UPS, hypervisor or planned work). The customer says nothing was changed, so confirm that with them.

**Separate follow-up (doesn't explain this ticket)**
- The line on backup gateway `hq-2` (`LINE-0021`) failed its probes twice, for about 10–15 s each, around 14:22:57 and 14:24:07.
- `hq-2` also shows its tunnels to `baf-1` and `bah-2` down since about 14:22:30. I didn't investigate why.

I submitted the diagnosis as **ongoing** with confidence 0.92.
