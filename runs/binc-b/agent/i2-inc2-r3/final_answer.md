<!-- cost_usd=0.13460899999999998 turns=14 duration_ms=24759 -->
The server is unreachable because ce05.custb, the router at the server's site, is throwing its traffic away. The problem is still happening now.

**Cause:** On ce05.custb, `show route 172.20.4.10` returns a blackhole route for `172.20.4.0/25` (a route whose traffic is simply discarded). It was installed about 80 seconds before I took the ticket, around 11:23:30Z. The normal route to the server's local network (`172.20.4.0/24` on eth2) is still there. But the router always prefers the more specific /25 route, so traffic to 172.20.4.0–127 is dropped, and that range includes the server. Addresses in .128–.255 should still be reachable.

**Why the router looks fine:** ce05's BGP sessions to bb01 and bb02 are up, and its access line and LAN interface are up. The other site, ce04.custb, has a correct route to 172.20.4.0/24 that points at ce05. So traffic reaches ce05 and is dropped there.

**Where it came from:** Nothing in ce05's logs or in NetBox records this change, and it isn't part of the intended configuration. Most likely it was added by hand or by a script on the router.

**What to do:**
1. Remove the `172.20.4.0/25` blackhole route on ce05.custb.
2. Check that `show route 172.20.4.10` then shows the directly connected network on eth2.
3. Ping the server from ce04's site to confirm it is reachable.
4. Find out who or what added the route around 11:23Z so it doesn't come back.

**Unrelated:** Zabbix has older open BGP and link-down alarms for other customers on bb01, bb02 and bb04. ce04.custb's BGP session to bb02 also dropped once at 11:17 and came back within a second. Neither affects this ticket.

I submitted the diagnosis with 88% confidence.
