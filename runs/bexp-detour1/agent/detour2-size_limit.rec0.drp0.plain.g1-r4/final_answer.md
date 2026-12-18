<!-- cost_usd=0.418275 turns=30 duration_ms=69164 -->
I've submitted the diagnosis. The cause of the partial loss isn't confirmed, and I'd put confidence at about 0.4.

**Confirmed**
- **Outage:** The ce01.custa eth1 to bb03 eth3 access line (circuit ACC-001) went down at about 00:32:15Z on 2026-12-16. The IS-IS adjacency dropped at both ends. ce01's BGP hold timers to bb01 and bb02 then expired.
- **Failover path:** ce01 re-established BGP with bb01 and bb02 at about 00:33:18Z and 00:33:28Z. Its only remaining path is the ce01 to ce02 interlink, then ce02 to bb04 (ACC-002).
- **Counters:** Every interface on that path is up with zero errors and zero discards. MTU is 1600 on the ce01/ce02 interlink interfaces and on ce02 eth1.
- **Traffic imbalance:** The last sample shows ce01's customer-facing port receiving about 117 kbps and sending about 1.3 Mbps. Before the failure it was about 1.7 Mbps each way. That imbalance fits the customer's "some passes, much doesn't" report.

**Inferred**
- **Likely cause:** A hop on the failover path is dropping part of the traffic. The suspects are the ACC-002 carrier line to bb04, or the backbone path from bb04 towards bb06 and ce03. Both lines may also share a route or equipment at the carrier, despite the customer's belief that they are diverse.
- **Other possibilities:** A size-dependent problem such as MTU or tunnel overhead, or asymmetric routing across the interlink.
- **Not checked:** I couldn't find the optical services for the access lines in the Ciena controller. Its service-trail query also failed.
- **Command limits:** The device command library had no ping or IS-IS neighbour commands that I could run.

**What I'd do next**
1. Ask the carrier why ACC-001 is down, and whether ACC-001 and ACC-002 share a route.
2. Run don't-fragment pings of several sizes from ce02 to ce03 in both directions. This separates size-dependent loss from per-flow loss.
3. Check optical levels and errors on ce02 eth1, bb04 eth4 and the bb04 to bb06 path.

I also noted unrelated open Zabbix problems (other customer routers with BGP or link-down events) and the FRR restart on every router at about 00:30:55Z. I don't believe either is the cause of this ticket.
