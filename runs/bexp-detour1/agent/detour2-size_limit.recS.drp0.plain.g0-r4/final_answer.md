<!-- cost_usd=0.3772164 turns=33 duration_ms=67563 -->
I've submitted the diagnosis, but I only found the trigger event, not the reason for the partial traffic loss. My confidence is about 0.4.

- **What failed:** the Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) lost carrier at about 00:32:15Z on 2026-12-16. bb03 logged "Network is down" on eth3, and the IS-IS adjacency between ce01 and bb03 dropped. It was still down at ticket time, with Zabbix triggers open on both ends.
- **Failover:** ce01's BGP sessions to bb01 and bb02 timed out and came back at 00:33:17 and 00:33:28. That fits ce01 now going out through its interlink to ce02 and then ce02's line to bb04. The ce02 and ce03 access lines, and their BGP, IS-IS and LDP, are up. No core link is down.
- **What I couldn't prove:** the ticket hints that the two lines may share a route. The Ciena data doesn't show it either way. The access lines aren't modelled as optical services there, and the service-trail calls failed with "response truncated". The core wavelengths I checked (bb04-bb05 and bb06-bb04) show up/up. Possible causes are ce01's traffic now depending on a single ce02 path, or a shared-risk problem on the carrier side.
- **Other findings:**
  - Many old, unrelated BGP and link-down problems on other CEs are still open in Zabbix.
  - NetBox change-log entries dated 2026-12-18 change the ce01 and ce02 eth2 interlink descriptions to customer switches. That is after the ticket time, so the timestamps need checking.

Recommended next steps:
1. Ask Carrier-A for the route details of ACC-001, ACC-002 and ACC-003 to confirm whether any segment is shared.
2. Check optical levels and alarms on the bb03 access line.
3. Check the interlink and the ce02 to bb04 path on ce01 and ce02 for MTU, drops and traffic asymmetry. The guard blocks full-table show commands, so these checks need per-interface or per-neighbour commands.
4. Get example failing and passing flows from the customer.
