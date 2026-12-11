<!-- cost_usd=0.6209137 turns=50 duration_ms=88447 -->
The cause is a carrier fault on ce01's access line, ACC-001 (Carrier-A, ce01.custa eth1 to bb03 eth3), and it is still down. I couldn't find the MTU problem the work notes suspect, and I couldn't find any loss on our side to explain why some inter-site traffic still fails.

**The line fault**
- Both ends lost the link at the same time, 11:17:51 UTC. ce01 eth1 is still enabled but shows "line protocol down". The link-down alarms on ce01 and bb03 are both still open.
- Nothing was reconfigured on the router, so this looks like a physical or carrier problem.

**Failover**
- Routing switched over correctly. ce01 now reaches site 2 over its link to ce02, then ce02's own access line ACC-002 to bb04, then through the core to bb06 and ce03.
- Routes look the same in both directions, and the BGP sessions to bb01/bb02 stayed up, so neither site's LAN routes were withdrawn.

**MTU**
- MTU settings are the same on every hop of the backup path: 1600 on the customer-facing links, 9100 in the core. That leaves room for 1500-byte customer packets plus the label overhead.
- None of those interfaces shows errors or discards. The optical circuits under bb04's core links are up with no alarms.
- Traffic counters show ce01→ce03 traffic arriving at ce03's port (about 754k sent and 757k delivered at 11:19:19). Large flows of 30–50 Mbit/s in the other direction reached ce01 right after the switch.
- The engineer's large-packet test was never finished. Nothing in our monitoring backs it up, and I had no ping tool to repeat it.

**Likely remaining cause:** probably the customer's firewalls, after the path change (traffic from ce01 now leaves through ce02): stale or one-sided sessions, or blocked "fragmentation needed" messages. This is an inference I haven't verified. I'm about 60% confident in the overall diagnosis.

**Next steps**
1. Open a fault ticket with Carrier-A for ACC-001 (down since 11:17:51 UTC) and ask for an ETR. Also ask for the physical route records of ACC-001 and ACC-002, since both are Carrier-A and their separate routing was only assumed.
2. Finish the MTU test from LAN to LAN (172.20.1.0/24 ↔ 172.20.2.0/24) in both directions. Use don't-fragment pings at 1400, 1472, 1500 and 1572 bytes.
3. Ask the customer to check firewall sessions and how they handle one-way traffic after the path change.
4. Once ACC-001 is back, confirm traffic has returned to the primary line.

**Not related to this ticket**
- Both of bb04's core links toward bb06 run through the same two optical shelves, so one shelf failure would take out both.
- A different customer, ce047.org029, lost its access link on bb06 at 11:19:13.
