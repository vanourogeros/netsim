<!-- cost_usd=0.8393357 turns=58 duration_ms=91289 -->
## Diagnosis: site aaa is cut off, and the problem is still ongoing (as of 00:02:36 UTC)

**What's wrong**
- **Both aaa gateways restarted together.** aaa-1 stopped reporting after 00:01:11 and was back around 00:01:36. aaa-2 stopped after 00:01:16 and was back around 00:01:46. I found nothing that shows why.
- **aaa-1 can't rejoin routing.** Its tunnels `gre1`, `gre3`, `gre11` and `gre12` now have MTU 1400, while peers use 1476. OSPF with hq-1 and aab-1 is stuck short of Full, and the logs name the MTU mismatch.
- **Impact:** aaa-1 is VRRP master but has no routes to other sites. Probes between host2 (172.16.2.0/24) and other sites are failing completely.
- **Unknown:** adjacencies were Full before the restart, but telemetry doesn't show when or how the 1400 setting was introduced.

**Do first**
1. Set MTU 1476 on those four aaa-1 tunnels.
2. Confirm OSPF reaches Full and the host2 probes recover.
3. Fix whatever applies the 1400 value, so it doesn't come back.
4. Find out why both gateways restarted at once.

**Other findings**

| Where | Issue | State and impact |
|---|---|---|
| bai-1 `gre93` to baj-1 | Same MTU mismatch (1400 vs 1476) since 23:48 | Ongoing. host13–host14 traffic still gets through on a longer path. |
| hq-2 `LINE-0021` | Line drops for a few seconds, about once a minute | Ongoing. I saw no customer impact on this secondary hub. Raise it with the ISP. |
| Site bal (host16) | Lost connectivity from about 23:44 to 23:48:40 | Recovered; cause not determined. |

**Check with the customer:** "Since a while" fits poorly with an aaa outage that began only about a minute before the ticket was opened. Ask which locations and applications are affected, and when it started. The earlier bal outage may be part of their complaint.

I submitted the diagnosis as **ongoing**, with confidence 0.82. It lists the aaa-1 MTU mismatch, both aaa restarts and the bai-1 mismatch as causes; the hq-2 and bal findings are in the summary and actions. I changed nothing on the network.
