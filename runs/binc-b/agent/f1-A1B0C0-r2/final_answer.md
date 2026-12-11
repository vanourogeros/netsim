<!-- cost_usd=0.1756151 turns=16 duration_ms=30190 -->
I've submitted the diagnosis, but only the line outage is confirmed. The cause of the partial failover is a hypothesis I didn't test on the devices, so confidence is about 0.5.

- **Outage:** The access line ACC-001 (ce01.custa eth1 to bb03 eth3, Carrier-A) went down at about 11:17:51 UTC. The IS-IS adjacency dropped and the link-down alarms are still open, so I assume it is still down. I didn't check live state on the devices.
- **Other lines:** ce02 and ce03 and their BGP sessions look normal.
- **Likely cause of "some traffic passes, much doesn't":** ce01 and ce02 are only joined inside site S1 through customer-owned switches. NetBox lists those switch ports at MTU 1500, while the rest of the path is 1600. After ce01 lost its line, its traffic must cross that path. Small packets would pass and larger ones would be dropped, which fits the symptoms.
- **Different routes:** Both lines are from Carrier-A, and Ciena had no service records for this customer. I couldn't confirm the two lines really take different routes.

**Next steps**
- Open a fault with Carrier-A for ACC-001 and ask about the physical route.
- Run DF-bit ping tests from ce01 to ce02 to confirm the MTU drop.
- Get the customer to raise the MTU on their S1 switches, or clamp the MSS on the CE interfaces.
- Correct the NetBox MTU values for the S1 switch ports.

There are also unrelated open Zabbix problems on many other customers' routers, which I didn't investigate.
