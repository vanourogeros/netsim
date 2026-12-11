<!-- cost_usd=0.1135411 turns=10 duration_ms=22836 -->
I submitted the diagnosis. I think the failover is incomplete because of an MTU mismatch on the customer's own switches. I didn't test packet sizes or read live interface MTUs, so that part is inference. My confidence is about 0.6.

- **Outage:** Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 11:17:51 UTC. The IS-IS adjacency dropped then, and Zabbix shows link-down problems on both ends. I found no recovery event, so I think it is still down.
- **Failover path:** ce01 now has to reach ce02 and bb04 through two customer-owned switches, sw1.custa-s1 and sw2.custa-s1. NetBox records their interlink ports at MTU 1500, while the CE and carrier-facing ports are 1600. That fits the engineer's test, where small packets passed and larger ones were lost.
- **Not checked:** I didn't find why ACC-001 failed. The Ciena search returned nothing, so I couldn't tell whether the two lines share a carrier route.

Next steps:
- Open a fault with Carrier-A for ACC-001.
- Ask the customer to raise the MTU on sw1 and sw2 to at least 1600, or lower the MTU or TCP MSS on the failover path.
- Finish the packet-size test with do-not-fragment pings.
- Read the live MTU on ce01 eth2, ce02 eth2 and bb04 eth4.
