<!-- cost_usd=0.5676116 turns=39 duration_ms=73680 -->
I submitted the diagnosis, but I couldn't establish the root cause or why only some traffic is lost. My confidence is low, about 0.4.

- **What failed:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 11:17:51Z. bb03 and ce01 both lost their IS-IS adjacency, and Zabbix shows the interface down. The problem is still open.
- **Failover:** ce01 now reaches the backbone only through its interlink to ce02. ce02's line to bb04 and ce03's line to bb06 are up, with BGP established to bb01 and bb02.
- **Possible shared fault:** A second Carrier-A line, ACC-047 (ce047.org029 to bb06 eth128), dropped at 11:19:13Z. That is about 80 seconds later. If both sit on the same carrier path, it would fit the customer's belief that their two lines were on diverse routes. That is an inference from timing and the shared provider. NetBox has no path data for these circuits.
- **Optical layer:** The optical controller shows no alarms. Every service it lists is up. It has no service for ACC-001, so that line isn't visible to it.
- **What I couldn't check:** IS-IS route commands on the CEs timed out, and the guard denied the adjacency listing. I couldn't confirm the path traffic takes after failover or where the loss happens.

The next step is to raise ACC-001 and ACC-047 with Carrier-A and ask whether they share fibre. Once the CE CLI responds, check the post-failover IS-IS paths and the interlink counters.
