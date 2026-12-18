<!-- cost_usd=0.3647119 turns=32 duration_ms=60562 -->
I've submitted the diagnosis. I'm only moderately confident in the cause: 0.4.

**Confirmed**
- ce01's access line to bb03 (ACC-001, Carrier-A, ce01 eth1 to bb03 eth3) went down at 00:32:15 UTC on 16 Dec. The port is admin up but the line protocol is down. It was still down at 00:34, so it looks ongoing.
- Traffic from ce01 should now go via ce02 and bb04, then across the core to bb06 and ce03. The device MTUs on that path look consistent (1600 on the access and interlink ports, 9100 in the core). Those interfaces are up, but the command output I read had no error or drop counters.

**Inferred, not proven**
- Small packets passing while large ones fail points to a hop on the failover path that silently drops oversize frames. The likely place is the bb04–bb06 core link, which runs through the Ciena optical gear (oadm02-b). I could only see up/down state there, not MTU or frame-size limits. Ciena shows those ports up, which doesn't rule out a size limit.
- Both access lines are Carrier-A, so the "different routes" assumption may be wrong.

**Not done**
- The ping and traceroute commands weren't in the command library, so I couldn't run the large-packet test myself.

**Next steps**
- Run DF-bit pings of increasing size hop by hop (ce01→ce02, ce02→bb04, bb04→bb06, bb06→ce03, then end to end). The size where loss starts shows which hop is dropping.
- Raise a fault with Carrier-A on ACC-001 and ask whether the two lines share any route or equipment.
- Ask the optical team to check the frame-size limit on the bb04–bb06 service.
- As a stopgap, lower the MTU or clamp TCP MSS on the customer-facing interfaces to what the path actually carries.

I noticed many other open Zabbix problems on unrelated customers' CEs (BGP peers down, link-downs). I didn't look into them, and they don't appear related to this ticket.
