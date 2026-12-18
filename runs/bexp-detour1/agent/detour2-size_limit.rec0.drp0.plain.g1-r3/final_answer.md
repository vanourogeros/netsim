<!-- cost_usd=0.3669371 turns=25 duration_ms=58590 -->
I submitted the diagnosis, but I couldn't confirm why some traffic fails. The failed carrier line is the confirmed fault, and it is still down.

- **Confirmed:** The Carrier-A access line ACC-001 (ce01 eth1 to bb03 eth3) went down at 00:32:15Z on 2026-12-16. ce01's BGP sessions to bb01 and bb02 dropped. They re-established at 00:33:17 and 00:33:28, now running via ce02's interlink and its line to bb04. Zabbix still shows the line down with 0 bps.
- **Cleared:** I found no errors, discards or down links on ce02 eth1, bb04 to bb06 or ce03 eth1. The visible Ciena services report up. This does not clear carrier-side hops or packet-size problems.
- **Inferred:** "Some traffic passes, much does not" while links are up and counters are clean points to a hop I can't see that is up but not forwarding everything. The candidates are the ce02 to bb04 line (ACC-002) or the ce01 to ce02 interlink, possibly sharing carrier infrastructure with ACC-001. An MTU mismatch is also possible, since the client ports are 1500 and the other links in the path are 1600 or higher. Confidence is about 0.4.
- **Tests that would confirm it:**
  - Run DF-bit ping size sweeps hop by hop.
  - Ask Carrier-A for the physical routes and fault status of ACC-001 and ACC-002.
  - Compare the live MTUs with the NetBox values.

I couldn't run these myself because ping wasn't available in the device command library. I also couldn't get a Ciena service trail (error 500).

Many unrelated Zabbix problems are open on other customers' routers and are not part of this ticket.
