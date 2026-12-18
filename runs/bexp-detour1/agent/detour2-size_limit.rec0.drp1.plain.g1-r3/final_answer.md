<!-- cost_usd=0.24024869999999998 turns=26 duration_ms=54555 -->
I've submitted the diagnosis, with confidence 0.4. The first part is confirmed and the second is inferred. I didn't find a measured fault on the failover path.

**Confirmed**
- ce01's Carrier-A line to bb03 (ACC-001) went down at about 00:32:15Z. It is still down.
- ce01's BGP sessions to bb01 and bb02 expired on hold timer at 00:32:21-24Z. They came back at 00:33:17 and 00:33:28Z, over the other path.
- ce01 now reaches the core only through the interlink to ce02, then ACC-002 to bb04.
- Earlier, at about 00:30:55Z, the ce01–ce02 interlink and bb04 eth4 both flapped. The disturbance was not limited to ACC-001.

**Inferred**
- A hop on the failover path is degraded, either the line to bb04 or carrier equipment I can't see.
- ACC-001 and ACC-002 are both Carrier-A, and NetBox says nothing about whether their routes are diverse.
- Some traffic passing and much failing fits a packet-size, one-direction or flow-specific fault.
- NetBox shows no MTU mismatch on the access or interlink ports (1600 throughout).
- The optical controller returned nothing tied to this customer.

**Next steps**
- Ask Carrier-A for the physical route of both lines.
- Run do-not-fragment pings of increasing size, in both directions, along ce01 → ce02 → bb04 → bb06 → ce03.
- Check errors and optical levels on ce02 eth1, ce02 eth2, ce01 eth2 and bb04 eth4.
