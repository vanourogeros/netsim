<!-- cost_usd=0.6950814000000002 turns=63 duration_ms=110386 -->
Carrier line ACC-001 (ce01.custa eth1 ↔ bb03 eth3) went down at 11:17:51 UTC and is still down. Traffic has moved to the backup path, but carries far less. I could not confirm an MTU fault on any router; the likely place is two optical transport links I can't fully inspect.

**What I found**
- **The outage:** at 11:17:51 bb03 logged "Network is down" on eth3 and the routing session on both ends of the line dropped. Both link-down alarms are still open, and ce01 eth1 shows down with no traffic.
- **The backup path works at the routing level.** Traffic now goes ce01 → interlink → ce02 → ACC-002 → bb04. From bb04 it splits over two links, bb04–bb05–bb06 and bb04–bb06, then reaches ce03. Routing and label sessions are all up.
- **But throughput between the two sites collapsed.** Before the outage it was up to about 50 Mbps. About 40–60 seconds later it fell to kB/s with occasional bursts, while small packets still pass.
- **No router on the backup path explains the large-packet loss.** Interlink and access ports are set to 1600 bytes, core ports to 9100, and client ports to 1500, both live and in NetBox. None of these ports shows drops or errors.
- **Most likely suspects:** the two bb04 core links on the backup path run over the optical network as CORE-004 and "EAP7/AAM7 #251". Both sit on the same pair of optical shelves (AAM7-6500-B and EAP7-6500-B). The normal path doesn't use them. They show as up, but the optical controller doesn't show their maximum frame size, so this needs checking. Confidence is about 55%.

**Next steps**
1. Open a fault ticket with Carrier-A for ACC-001. Getting that line back is the quickest fix for the customer.
2. Finish the engineer's test: no-fragment pings from ce01 to ce03 at 1400, 1472 and 1500 bytes, testing each of bb04's two core links separately.
3. Check the maximum frame size on the two optical links above. They should carry 9100-byte frames like the links on the normal path.
4. If a size limit is confirmed, lower the TCP packet size (MSS) on the customer firewalls as a stopgap.
5. Ask Carrier-A whether ACC-001 and ACC-002 really take different physical routes. Separately, both of bb04's core links depend on that one pair of optical shelves.

The other open alarms (ce047.org029 on bb06 and older orgNNN CPE alarms) are unrelated to this ticket.
