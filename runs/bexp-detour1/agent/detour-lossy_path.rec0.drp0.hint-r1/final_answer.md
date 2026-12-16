<!-- cost_usd=0.5148828000000001 turns=43 duration_ms=76563 -->
I submitted the diagnosis with low confidence (0.35), because I confirmed the link failure but not the packet loss.

- **What failed:** The ce01.custa eth1 access line to bb03 is down and still open in Zabbix. IS-IS on that line dropped at 00:32:15Z and came back at 00:34:20Z. It dropped again at 00:35:20Z and stayed down. The BGP sessions from ce01 to bb01 and bb02 also dropped and re-established during the flap.
- **Failover path:** Traffic now goes from ce01 over the interlink to ce02, then to bb04. From bb04 it is split between bb05 and bb06 on its way to ce03. Routing looks correct on every hop I checked.
- **What I couldn't find:** There are no errors or discards on any of those hops, and the byte rates match at both ends of each link. I couldn't run pings or traceroutes from the routers, so I couldn't locate the loss the customer sees. The optical controller's trail calls failed, so route diversity is unconfirmed.
- **Diversity doubt:** The optical inventory shows bb01 and bb02 on the same shelf, REB5-6500-B. That fits the customer's doubt that the two lines take different routes.

I recommended three things:
- Escalate the ce01 access line to the carrier.
- Run a fixed-flow loss test from ce01 to ce03 to see whether the loss is on only one of the two branches.
- Check the optical shelves and the line diversity.
