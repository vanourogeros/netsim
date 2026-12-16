<!-- cost_usd=0.4797131 turns=44 duration_ms=78864 -->
I've submitted the diagnosis. I'm about 50% confident in the cause. The outage itself is confirmed, but I couldn't prove why transfers stall.

- **What's wrong:** Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) is down and still down at 00:37 UTC. It flapped first: IS-IS dropped at 00:32:15, came back at 00:34:20, and dropped for good at 00:35:20.
- **Where traffic goes now:** The failover path is ce01 → ce02 → bb04 → bb05 → bb06 → ce03. It carries about 1.8 Mbps, against about 4.4 Mbps before the failure, which fits the slow, stalling transfers.
- **Not an MTU fault:** MTU is 1600 on the access and interlink ports and 9100 on the core links. Zabbix shows no errors or discards on bb03 to bb06. The bb04 to bb06 IS-IS adjacency is up.
- **The two lines aren't truly diverse:** Both of bb04's core links (to bb05 and to bb06) run over the same Ciena optical pair, AAM7-6500-B and EAP7-6500-B. Everything that fails over also depends on the single ce02 to bb04 access line.
- **What I couldn't confirm:** The carrier's reason for the outage isn't visible to us. I couldn't get bb04's route to ce03, because the command timed out. So I don't know why traffic takes bb05 and not the direct link to bb06. Congestion or loss on the single surviving path is the most likely cause of the stalls.

Next steps: open a fault with Carrier-A on ACC-001, and check bb04's IS-IS routes and the load on ce02 eth1 and bb04 eth4. A large-packet test between ce01 and ce03 would confirm loss. Review the shared optical path with the customer.
