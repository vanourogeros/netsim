<!-- cost_usd=0.46305879999999994 turns=27 duration_ms=71487 -->
I've submitted the diagnosis, but my confidence is low (0.4). I found the outage but not the cause of the partial traffic loss.

**What's wrong:** The carrier access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 00:32:15 UTC on 2026-12-16. Both ends dropped the IS-IS adjacency. ce01's BGP sessions to bb01 and bb02 then timed out. They came back up around 00:33 over the only path left, the interlink to ce02, which uses the ACC-002 line via bb04. The line is still down at ticket time (Zabbix shows status 2 with zero traffic).

**What I couldn't establish:**
- **Cause of the line outage:** Nothing was logged except the link-down itself.
- **Why the failover is incomplete:** The core links and optical services I checked are up with no errors. All of site 1's traffic is now squeezed onto one access line and the ce01–ce02 interlink, which would fit the customer's symptom. The interlink also shows a few outbound discards on ce01 eth2.
- **Whether the two lines really took different routes:** NetBox shows the lines landing on bb03 and bb04. The core links run through optical ADMs that appear to be shared (oadm01-b carries both bb02–bb03 and bb01–bb06). I couldn't confirm a shared fibre because the Ciena service-trail calls returned 500 errors.
- **Router state:** I couldn't run `show isis neighbor` on ce02 because it isn't in the command library, so I haven't checked whether any routes still point at the dead ce01/bb03 path.

**Recommended next steps:**
1. Raise a fault with Carrier-A for ACC-001 and ask for the physical routes of both lines.
2. Check the routing tables and BGP/IS-IS state on ce01, ce02 and ce03 for stale routes.
3. Check MTU and discards on the interlink and on ACC-002's capacity.
4. Keep the ticket open until ACC-001 is restored.

I also noted the unrelated long-standing Zabbix problems on other customers, an FRR restart on all routers about 90 seconds before the fault, and some post-ticket NetBox documentation edits.
