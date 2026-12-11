<!-- cost_usd=0.1499994 turns=16 duration_ms=26362 -->
The server is unreachable because ce05.custb, the router in front of it, is dropping its traffic. The problem is still going on as of 11:24:51Z.

**Cause:** ce05.custb (site custb-s4) has a blackhole route for **172.20.4.0/25**, added about 11:23:31Z (it was 1m20s old when I checked). It is more specific than the normal route to the LAN, 172.20.4.0/24 on eth2. So ce05 discards anything sent to 172.20.4.0–127, which includes the server at 172.20.4.10.

**Evidence:**
- On ce05, `show route 172.20.4.10` returns `K>* 172.20.4.0/25 unreachable (blackhole)`.
- An address in the upper half still works: `show route 172.20.4.200` shows it directly connected on eth2.
- ce05's eth2 is up with 172.20.4.1/24. The other site's router, ce04.custb, has a valid route to 172.20.4.0/24 via ce05. The custb routing sessions to the backbone are up.
- That's why the router "looks up" to the customer: its links and routing sessions are fine, but it throws away traffic to that half of the LAN.
- No log entry or inventory change explains the route. It was probably added by hand or by a script on the router.

**What to do:**
1. Remove the route on ce05.custb (for example `ip route del blackhole 172.20.4.0/25`) and check that 172.20.4.10 resolves to the eth2 route again.
2. Find out who or what added it and make sure it doesn't come back after a reboot.
3. Test again from the customer's other site (172.20.3.0/24) and confirm with the customer.

**Other findings, not related to this ticket:**
- At 11:17Z the routing session between ce04.custb and bb02 dropped once and came back within about a second.
- Customer custa's routers ce01 and ce03 had link and routing drops, all recovered by 11:22:43Z.
- Zabbix has many older open alerts on unrelated customer routers.
