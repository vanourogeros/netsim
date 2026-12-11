<!-- cost_usd=0.8204101 turns=54 duration_ms=102596 -->
Site 1 has been on its backup path since 11:17:51 UTC, and that path checks out healthy. The cause is that the carrier access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down then and is still down. The MTU theory isn't supported by anything I can see.

**What happened**
- bb03 eth3 went down first, and the routing session to ce01 dropped a moment later. bb03's port shows as down; ce01's port is up but sees no link from the other end.
- That points to the line or the bb03 port, not to ce01. Nothing else was logged around that moment.

**Failover worked**
- Routing switched over in about a second. Site 1 now reaches site 2 via ce01 → ce02 → ACC-002 → bb04 → bb05 or bb06 → ACC-003 → ce03, and the return route is in place.
- The second line (ACC-002) and the site 2 line (ACC-003) stayed up throughout, so the two site 1 lines did not fail together.

**MTU**
- Every hop on the backup path matches the inventory: 1600 on the access and interlink ports, 9100 on the core links. That is enough for full-size customer packets.
- There are no errors or discards on any of these interfaces. The traffic counters show site 1's traffic carried through ce02 and bb04 at matching rates.

**What I couldn't confirm**
The customer's "some traffic passes, much doesn't" and the lost large packets don't show up anywhere in our monitoring. If that loss is real, the most likely place is the customer firewalls reacting to the path change (for example, how they handle packet sizes or their connection state). A test run during the second of switchover would also explain it. My confidence is about 0.6.

**Next steps**
1. Raise a fault with Carrier-A for ACC-001, and check bb03 eth3 locally (optics, port state).
2. Redo the packet-size test properly: from the site 1 LAN to the site 2 LAN, with "don't fragment" set, at 1472, 1500 and 1572 bytes, and record the results.
3. Ask the customer for the affected connections (source, destination, ports) and times.
4. Tell the customer site 1 has no redundancy until ACC-001 is fixed. Once it's back, confirm routing moves back to ce01's own line, and ask Carrier-A whether the two site 1 lines really take different physical routes.

The other open alarms belong to other customers and aren't related to this ticket.
