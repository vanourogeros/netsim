<!-- cost_usd=0.32048730000000003 turns=24 duration_ms=55099 -->
I've submitted the diagnosis, but my confidence is only about 0.4. The line fault is established. The cause of the partial traffic loss is a hypothesis.

- **What failed:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) lost carrier at about 00:32:15Z on 2026-12-16. Zabbix still shows both ends down, with no errors or discards. The Ciena optical layer is clean, so the fault looks like it's in the carrier's circuit.
- **Failover:** Routing recovered in about a minute. ce01's BGP sessions to bb01 and bb02 dropped at 00:32:21-27Z and came back at 00:33:17-28Z, presumably via ce02 over the interlink.
- **Partial loss, unconfirmed:** ce01's traffic now crosses the interlink to ce02, which NetBox shows running through customer-owned L2 switches that we don't manage. Traffic that passes and traffic that doesn't would fit an MTU or filtering problem on that path. I could not check the switches. ce01 and ce02 eth2 are both set to MTU 1600.
- **Line diversity:** All three of the customer's access lines are with Carrier-A, so the belief that they take different routes is unverified.

Next steps for you:
- Open a ticket with Carrier-A for ACC-001. Ask for the physical route of all three lines.
- Ask the customer for the MTU and configuration of the two switches.
- Run DF-bit ping tests between ce01 and ce02, and between the two sites.

The diagnosis also lists FRR restarts on ce01, ce02 and bb06 at about 00:30:54Z, whose cause I didn't find.
