<!-- cost_usd=0.4011488 turns=25 duration_ms=53748 -->
I've submitted the diagnosis, with low confidence (0.4). The cause I'm sure of is that the access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 17:44:30. I could not confirm why the failover is only partial.

- **What I saw:** ce01 and bb03 both logged the IS-IS adjacency drop. Both interfaces still show oper=down at 17:46. ce01's BGP sessions to bb01 and bb02 flapped and came back at 17:45:45. NetBox shows no config change since the 17:42 inventory load.
- **Failover path:** All of ce01's traffic now crosses the 500-metric interlink to ce02 and leaves through ACC-002 to bb04. ce01 eth2 and ce02 eth2 show tx drops and queue backlog while pushing about 20 Mbps. bb03 and bb04 also show backlog on their core links.
- **Likely reason it's partial (not verified):** The interlink is configured with `no isis hello padding`, which hints at an MTU limit. That would let small packets through and drop large ones. I could not check the sw1/sw2 configs because the tools return 'unknown device' for them.
- **Still ongoing:** The line was still down at 17:46, so I think the customer problem is still present.

**For the engineer on duty:**
- Raise a ticket with Carrier-A for ACC-001.
- Check the MTU and drops on every hop of the interlink with large DF-bit pings.
- Compare where ACC-001 and ACC-002 actually run against the customer's belief that they are diverse.

I also flagged custa host traffic (172.20.1.10) reaching custb hosts (172.20.3.10, 172.20.4.10), which is worth checking for unintended customer-to-customer reachability.
