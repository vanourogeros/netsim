<!-- cost_usd=0.34093809999999997 turns=27 duration_ms=68119 -->
I've submitted the diagnosis. The ce01 access line is down, but I couldn't confirm why the failover is incomplete.

- **Root cause:** ce01.custa's access line to bb03 (ce01 eth1, bb03 eth3) went down at 00:32:15Z on 2026-12-16, and it was still down when I checked (about 00:34Z). The IS-IS adjacency dropped and the BGP sessions to bb01 and bb02 reset, then came back over another path. The interface shows zero traffic and no errors, which fits a carrier or line fault. ce02 and ce03 are healthy.
- **Why the failover is incomplete (my inference, not proven):** ce01 now reaches everything through its interlink to ce02, which NetBox shows running via the customer switches sw1 and sw2 on 1G ports with no MTU recorded. Those ports probably have a 1500 MTU or limited capacity, while ce01 and ce02 use MTU 1600 and MPLS labels. That would drop large or labelled packets, which fits "some passes, much doesn't".
- **Supporting traffic data:** ce01's traffic toward ce02 fell from about 1.7 Mbps to about 43 kbps. ce02 receives about 1.3 Mbps from bb04 but sends only about 51 kbps back out.
- **Why it's unproven:** there is no ping or MTU command in the library, so I couldn't test the path. There is also no switch telemetry.
- **Unverified diversity claim:** the Ciena controller has no record of the custa access lines or bb04, so I couldn't check whether the two lines really take different routes.
- **Recommended actions:**
  1. Open a carrier ticket for the ce01-bb03 line and ask for the physical routes of both lines.
  2. Check optical levels on ce01 eth1 and bb03 eth3.
  3. Run DF-bit pings of 1500, 1572 and 1600 bytes across ce01-sw1-sw2-ce02.
  4. Raise the MTU on the customer switches to at least 1600.
- **Other findings:** many unrelated BGP peer-down problems are open for other customers, about 20 of them from the network-wide FRR restart around 00:31Z. NetBox also shows the interlink cable records were created on 2026-12-18, after the incident.
