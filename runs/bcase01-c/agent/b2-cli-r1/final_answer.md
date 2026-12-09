<!-- cost_usd=0.46095669999999994 turns=28 duration_ms=64997 -->
I've submitted the diagnosis. Here's the short version for you.

**Cause:** The carrier access line ACC-001 (ce01.custa eth1 ↔ bb03 eth3) went down at about 18:55:40 UTC. No alert fired for it.

**Impact:** ce01 now reaches everything through the interlink to ce02, then ACC-002 to bb04. IS-IS/LDP and BGP took roughly 75 s to converge, and traffic was black-holed in that window.

**Current state:** Traffic between the sites is flowing again over the backup path. The ce01–ce02 interlink shows small tx drops (about 15 per sample), so some degradation may remain.

**Why the customer sees weak failover:** Everything now depends on ACC-002 and the interlink, so they have no redundancy until ACC-001 is restored. I found no fault in IS-IS, LDP or BGP on the backbone.

**Confidence is moderate (0.55).**
- All devices restarted at about 18:54:22, so there is no history to compare against.
- Flow data is sampled 1:100.
- I couldn't check the interlink's MTU, speed or duplex, because `show interface` isn't permitted.

**Next steps:**
1. Raise ACC-001 with Carrier-A.
2. Ask the carrier whether ACC-001 and ACC-002 share a duct or other physical risk.
3. Check the interlink and ACC-002 for drops and capacity.
4. Ask the customer for specific failing flows.
5. Add an alert for access-line down.

There were no BGP alerts, but ce04.custb and ce05.custb logged BGP OPEN failures to bb01 (10.255.0.1) at 18:54. That is probably restart noise, but it's worth a look.
