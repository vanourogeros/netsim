<!-- cost_usd=0.4047993 turns=35 duration_ms=55435 -->
The server is unreachable because ce05.custb, the router at the server's site, is throwing away all traffic to 172.20.4.0–127. It is still happening as of the ticket time (11:24:51Z).

**Cause:** ce05.custb has a blackhole route for 172.20.4.0/25 that is not part of its routing config. It is a "K" (kernel) route that showed up around 11:23:30Z, about 80 seconds before the ticket. It is more specific than the server LAN's 172.20.4.0/24, so traffic to anything in .0–.127, including the server at .10, is dropped before it reaches the LAN. A check on 172.20.4.200 still points to the LAN, which confirms only the lower half is affected.

**Evidence:**
- **Routing is fine:** both sites have routes to each other's LAN, and the network routers forward correctly toward ce05. All routing sessions and interfaces are up, with no errors or discards.
- **Traffic stops at ce05:** up to about 11:23:34, ce05 passed up to 20–30 Mbps from the core onto the server LAN. From 11:23:39 it receives only 10–30 kbps from the core and sends about 0 bps to the server LAN, while ce04.custb at the other site keeps sending.
- **No record of who added it:** no device log entry or inventory change matches the route, so it was most likely added by hand or by a script.

**Recommended actions:**
1. On ce05.custb, delete the route (e.g. `ip route del blackhole 172.20.4.0/25`), then confirm traffic flows onto the server LAN again and the customer can reach 172.20.4.10.
2. Find out who or what added it around 11:23:30Z (shell history, automation or DDoS-mitigation scripts) so it doesn't come back.
3. Consider a monitoring or config-compliance check that flags unexpected blackhole routes on customer routers.

**Unrelated findings:**
- The routers restarted around 11:16, and one routing session on ce04.custb dropped briefly afterwards and recovered.
- A routing session to the other customer, custa, flapped at 11:21.
- All open monitoring alarms are for other organisations.
