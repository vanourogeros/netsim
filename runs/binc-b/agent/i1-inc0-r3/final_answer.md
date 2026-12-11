<!-- cost_usd=0.6463273999999999 turns=50 duration_ms=101902 -->
Customer custa's primary carrier line (ACC-001, ce01.custa eth1 ↔ bb03 eth3) lost carrier at 11:17:51 UTC and is still down. Routing failed over correctly, but I couldn't find where the partial loss the customer reports is happening. I'd put confidence at about 0.6.

**The line failure**
- Both ends logged "Network is down" and dropped their IS-IS adjacency at 11:17:51. Zabbix link-down alarms on both ends opened at 11:17:54 and are still open.
- The line carries 0 bps in both directions.

**Failover**
- ce01 now sends traffic over its interlink to ce02, then out the second line (ACC-002) to bb04. IS-IS, LDP and BGP on that path are all up.
- Routes are correct in both directions: ce01 → ce02 → bb04 → bb05/bb06 → ce03, and back via bb04 → ce02.
- MTU is 1600 on all access and interlink ports and 9100 on the core, so there's room for the MPLS labels.
- No interface on the backbone or the customer routers shows errors or discards. The two optical services on the transport controller are up.

**The partial loss**
- Traffic between the customer's sites moved onto the backup path at 11:17:54.
- From about 11:18:35, their throughput fell from roughly 20–50 Mbps to under 2 Mbps.
- Another customer's traffic (custb) dropped at the same moment, and no counter anywhere shows packets being dropped. So the fall may be on the traffic-source or customer side, not loss in our network.

**Line diversity**
Both lines are from the same carrier (Carrier-A), and NetBox records no route diversity for either. One carrier fault could take out both.

**Next steps**
1. Raise a fault with Carrier-A for ACC-001 and ask for a restoration time.
2. Ask Carrier-A whether ACC-001 and ACC-002 share any duct, node or fibre, and record the answer in NetBox.
3. Watch ce02 eth1, bb04 eth4 and the ce01–ce02 interlink for congestion while traffic is on the backup.
4. Get specific failing flows from the customer, and check whether their firewalls track sessions per path.
5. Once ACC-001 is back, confirm ce01's adjacency with bb03 comes back up and traffic returns to it.

Two unrelated things: all routers restarted their routing software at 11:16:30, before the outage, and recovered on their own. Some other customers' routers have long-standing alarms that have nothing to do with this ticket.
