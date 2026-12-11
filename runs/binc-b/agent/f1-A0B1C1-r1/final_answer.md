<!-- cost_usd=0.4758943 turns=45 duration_ms=72269 -->
I've submitted the diagnosis, but I did not find the cause of the partial loss, so confidence is low (0.3).

- **What I confirmed:** ce01.custa's carrier line to bb03 went down at about 11:17:51 UTC, and it is still down. bb03 eth3 and ce01 eth1 both show the line down, and the IS-IS adjacency is down. I found nothing in the logs or the optical inventory that explains the line fault.
- **Failover path:** ce01 now reaches ce03 over the interlink: ce01 to ce02, ce02 to bb04, then bb04 to bb06 (or via bb05). The routes confirm this.
- **MTU theory not supported:** every live interface MTU on that path matches NetBox. All CPE and access ports are 1600 and all core links are 9100. I did not see an MTU mismatch on any interface. I could not check MPLS/LDP MTU or run large-packet pings, because the command guard blocked the broad commands.
- **One real symptom:** ce01 eth2 (the interlink to ce02) has had low outbound discards (about 1 to 6 per second) since the line failed. They were 0 before. I can't tell whether that explains "much traffic doesn't pass".
- **Diverse routes:** I have no evidence on whether the two lines share a route. The optical inventory has no services for this customer.

Next steps, in the diagnosis:
1. Open a carrier fault for the bb03 line and check its physical route against the other lines.
2. Finish the engineer's MTU test with DF-bit pings from ce01 to ce03. Run it over both bb04 paths, via bb05 and via bb06.
3. Check LDP/MPLS MTU and drop counters on ce02 and bb04.

Many other CE routers have BGP peers or links down. I listed them in the diagnosis as unrelated.
