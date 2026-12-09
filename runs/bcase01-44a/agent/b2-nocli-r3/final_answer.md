<!-- cost_usd=0.6581377 turns=34 duration_ms=60708 -->
The cause I'm sure of is that ce01's access line to bb14 (ACC-001, ce01:eth1 to bb14:eth3) lost carrier at 19:00:15Z and is still down. The reason some inter-site traffic fails afterwards is only partly explained, and I couldn't prove it, so I put confidence at 0.5.

- **The outage:** both ends logged the IS-IS adjacency going down at the same instant, and the counters show the interface down with no traffic since. No alert fired for it, and nothing else in the backbone changed in this window.
- **After the failure:** all ce01 traffic goes through the ce01-to-ce02 interlink and out ce02's line to bb21. The two sites are now sharing one line, so there is no redundancy left.
- **Why much traffic still fails:** I can't say for sure. The interlink shows tx drops and backlog, and many probes and TCP flows from ce01's host show no visible replies. The interlink is also the only link with `no isis hello padding` configured, which is often a workaround for an MTU problem. I couldn't test the MTU with these tools.
- **"Different routes":** NetBox shows the two lines landing on different backbone routers (bb14 and bb21), both with Carrier-A. It records nothing about a shared conduit, so I couldn't verify the customer's belief that the lines are physically diverse.

Next steps for the engineer on duty:
1. Raise ACC-001 with Carrier-A and ask whether it shares a path with ACC-002.
2. Run DF-bit pings of 1400 to 1500 bytes across the interlink to check the MTU.
3. Check capacity and queue drops on the interlink and on ce02's line to bb21.
4. Add an alert for access-line carrier loss.
