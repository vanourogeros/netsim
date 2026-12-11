<!-- cost_usd=0.22586950000000003 turns=26 duration_ms=43709 -->
The server can't be reached because ce05.custb, the router at the server's site, is dropping its traffic. A blackhole route for **172.20.4.0/25** was added on it at about **11:23:31Z**. The problem is still going on.

**What's wrong**
- `show route 172.20.4.10` on ce05.custb returns `K>* 172.20.4.0/25 unreachable (blackhole)`, added 1 min 20 s before the ticket.
- That route is more specific than the LAN route 172.20.4.0/24 on eth2, so traffic for 172.20.4.0–.127 (including the server) is dropped on the router. Addresses in the upper half still work: 172.20.4.200 goes out eth2 as normal.
- Traffic to the LAN stopped at the same moment. Outbound on eth2 was 3–30 Mbps until about 11:23:30 and has been about 0 since.
- Everything else on the path is healthy:
  - eth1 (the uplink to bb02) and eth2 (the LAN port) are both up with no errors.
  - Routing to the core is normal (BGP to bb01 and bb02, IS-IS and LDP all up).
  - ce04.custb at the other site has a correct route to 172.20.4.0/24 via ce05.
- The blackhole is a kernel route, not part of the router's routing configuration. Someone or something probably added it by hand or with a script. There's no matching log line and no NetBox change, so I couldn't tell who.

**What to do**
1. On ce05.custb, remove the route (`ip route del blackhole 172.20.4.0/25`) and check that 172.20.4.10 now resolves to the eth2 route.
2. Find out who or what added it at 11:23:31Z (shell history, automation, any blackholing tool) so it doesn't come back.
3. Test reachability from ce04.custb's LAN and check that outbound traffic on eth2 returns.

**Not the cause**
- ce05.custb's routing software restarted at 11:16:31 but recovered within a minute, and traffic was normal afterwards.
- Several short BGP and IS-IS flaps on custa/custb routers between 11:17 and 11:22 all recovered.
- The open Zabbix alarms are for other customers.

`show arp` on ce05.custb timed out twice, so I couldn't check whether the router has the server's MAC address.
