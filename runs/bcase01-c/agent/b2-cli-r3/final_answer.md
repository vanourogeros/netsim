<!-- cost_usd=0.37945180000000006 turns=33 duration_ms=48945 -->
I've submitted the diagnosis, with confidence 0.55. The link failure is confirmed, but I couldn't pin down exactly where the partial traffic loss happens.

- **Cause:** The access line ACC-001 (ce01.custa eth1 to bb03 eth3) lost carrier at 18:55:37Z. Both ce01 and bb03 logged the adjacency dropping at that instant, so the fault is the line or carrier, not ce01's configuration.
- **Failover:** ce01 now sends everything through ce02 over the interlink, which has an IS-IS metric of 500. From there it uses ACC-002 to bb04. The two lines are therefore not independent in practice, which fits the customer's belief that they took different routes.
- **Partial loss:** The BGP sessions from ce01 dropped and only came back at about 18:56:53. Flows show unanswered ICMP and one-way TCP traffic between 18:55 and 18:57. The interlink also shows a few dropped packets under load.
- **Current state:** Routing has reconverged and traffic is flowing, but ACC-001 is still down. I couldn't confirm whether loss continues on the interlink.
- **Odd timing:** All FRR daemons restarted on ce01, ce02, bb03 and bb04 at 18:54:22, about 80 seconds before the link failed. I don't know why.
- **Alerting:** No alerts fired in the last 24 hours, even though the link went down.

The recommended actions are to escalate ACC-001 with Carrier-A and ask whether ACC-001 and ACC-002 share a physical path. Also watch the interlink for drops while ACC-001 is down, and find out why FRR restarted.
