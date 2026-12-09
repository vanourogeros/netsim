<!-- cost_usd=0.43491029999999997 turns=29 duration_ms=52152 -->
The diagnosis is submitted, at 0.5 confidence. I found the trigger but could not explain all the loss.

- **Trigger:** ce01's access line to bb03 (ACC-001, ce01 eth1 to bb03 eth3) went down at 18:55:37. The IS-IS adjacency dropped on both ends. It was still down at 18:57.
- **Failover path:** all ce01 traffic now goes over the 500-metric interlink to ce02 and on to bb04. That is a single shared path, so the two lines are less diverse than the customer thought. The interlink shows queue backlog and tx drops under load.
- **BGP flap:** just before the line failed, at 18:55:06, the BGP sessions across the backbone flapped. bb01 hold-timed out every peer. ce01's sessions to bb01 and bb02 dropped again at 18:55:45 and only came back at 18:56:52. I don't know why bb01 did this.
- **Return traffic gap:** return traffic from ce03's host 172.20.2.10 stopped arriving at ce01 at 18:55:31. That fits "some traffic passes, much doesn't", but I couldn't prove why it fails.
- **Not confirmed:** the physical cause of the line failure. No alerts fired.

Suggested next steps:
1. Ask Carrier-A about ACC-001.
2. Check bb03 and bb01 for stale routes toward ce01.
3. Test the interlink with large pings. It has `no isis hello padding` and `lsp-mtu 1400`, which may hide an MTU problem.
4. Ask the customer to re-test specific failing flows.
