<!-- cost_usd=0.9916291 turns=78 duration_ms=163401 -->
I've submitted the diagnosis, at low-to-moderate confidence (0.45). The carrier line outage is confirmed and still ongoing. Routing failed over correctly, but I could not prove where the customer's traffic is being lost.

**What failed:** access line ACC-001 (Carrier-A, ce01.custa eth1 to bb03 eth3) went down at 11:17:51 UTC and is still down at 11:19:41. bb03's port shows as down, and ce01's port shows no signal from the line. bb03 logged the drop slightly before ce01, so the fault is at the bb03 end of the line: either that port or the carrier hand-off.

**Failover:** routing worked. Within about 2 minutes, site 1 traffic moved to ce01 → link to ce02 → backup line ACC-002 → bb04, then across the core to ce03. All routers agree on the new path in both directions.

**What I checked on the new path, and found clean:**
- Packet size limits are consistent on every hop.
- No interface errors or drops anywhere.
- All optical links are up.
- No other log or alarm events after 11:17:51.

**Why "some traffic passes, much doesn't": not proven.** On the backup path, custa's traffic is mixed with another customer's traffic. Without ping or flow data I couldn't separate them. The likely causes are:
- All of site 1 now runs through the single ce01–ce02 link and ACC-002.
- The customer's firewalls may be dropping sessions that switched paths.

**The "different routes" belief is wrong in two ways:**
- Both access lines are with the same carrier, Carrier-A.
- Both of bb04's core links (to bb05 and to bb06) run over the same pair of optical shelves (AAM7-6500-B and EAP7-6500-B). The backup path can be cut by a single optical fault.

**Next steps:**
1. Check on bb03 whether eth3 was shut down locally or for maintenance, then open a fault with Carrier-A for ACC-001.
2. Check bb03 eth3's optics and patching, and bring the port back up once the line is restored.
3. With the customer, run large pings with the don't-fragment flag set from 172.20.1.0/24 to 172.20.2.0/24, and have them check their firewalls for dropped sessions.
4. Watch load on the ce01–ce02 link and ACC-002 until ACC-001 is back.
5. Raise the shared-risk finding and ask Carrier-A for its route-diversity records for both lines.
