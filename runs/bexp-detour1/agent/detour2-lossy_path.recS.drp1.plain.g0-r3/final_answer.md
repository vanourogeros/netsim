<!-- cost_usd=0.2717118 turns=23 duration_ms=51643 -->
**Diagnosis submitted: the problem is still ongoing.**

- **Failed line:** the Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) is down. Its ISIS adjacency dropped at 00:32:15 and came back at 00:34:20. It dropped again at 00:35:20 and has stayed down. ce01's BGP sessions to bb01 and bb02 also dropped with Hold Timer Expired at about 00:32, then re-established.
- **Why failover is poor:** ce01 now has only the interlink to ce02. Its traffic goes ce01, then ce02, then ACC-002 to bb04. The ce01-to-ce02 interlink shows continuous outbound discards (about 28 to 49 per second). Before the failure, ce01 eth1 was receiving 20 to 46 Mbps. That fits the symptom of large transfers stalling while small tests work.
- **"Different routes" may be wrong:** both ACC-001 and ACC-002 are Carrier-A circuits, so they may share a path. I couldn't confirm this, because the Ciena optical searches returned nothing and the service-trail call failed.

I recommended raising a fault with Carrier-A for ACC-001 and asking them for the actual paths of both lines. I also recommended checking the optics and counters at both ends. Easing the interlink bottleneck with QoS or traffic steering would help until the line is restored. The customer firewalls aren't implicated. Many other Zabbix problems are open for other customers, and they look unrelated.
