<!-- cost_usd=1.0270365 turns=68 duration_ms=106272 -->
## Ticket result: site aaa is still down

**Current fault (site aaa, 172.16.2.0/24)**
- **Outage start:** both gateways restarted within seconds of each other. aaa-1 went silent around 00:01:14Z and returned at 00:01:36Z. aaa-2 went silent around 00:01:16Z and returned at 00:01:46Z, so it never took over.
- **Why it hasn't recovered:** aaa-1 came back with MTU 1400 on its GRE tunnels, while its peers use 1476. OSPF to hq-1 and aab-1 is stuck in ExStart/Exchange.
- **Impact:** probes to and from host2 are at 100% loss.
- **Not established:** the logs don't show why the gateways restarted; a shared power or site event is only my inference. I also didn't see aaa-1's MTU before the restart.

**Immediate fix:** set aaa-1 `gre1`, `gre3`, `gre11` and `gre12` to MTU 1476 and make it persistent. Then check that OSPF reaches Full and that probes to host2 recover. After that, find out why both gateways restarted and confirm aaa-2 can take over.

**Other findings**

| Device | Problem | State | Impact |
|---|---|---|---|
| bal-1 | OSPF routes dropped out of the forwarding table, about 23:44:40–23:48:40Z | Resolved, cause unknown | Site bal lost connectivity to other sites for about 4 minutes |
| bai-1 ↔ baj-1 | MTU 1400 vs 1476 on `gre93`, OSPF stuck since 23:48Z | Ongoing | Traffic takes a longer path, with higher latency |
| hq-2 | ISP line LINE-0021 drops for 10–15 s about once a minute | Ongoing | No probe impact seen (standby), but HQ redundancy is weaker |
| bah-2 | `ospfd` crashed at 23:57Z and recovered about 23:58:40Z | Resolved | None identified (standby) |

I also saw slight probe loss (under 1%) on paths involving site bai, which I haven't explained.

**Check with the customer:** the ticket says "since a while", but the aaa outage was only about 70 seconds old when it was opened. Some of the complaint may be about the earlier bal outage, so ask which locations and applications were affected, and from when.

I submitted the diagnosis as **ongoing**, with confidence 0.78. I made no changes to any device.
