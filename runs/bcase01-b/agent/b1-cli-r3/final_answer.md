<!-- cost_usd=0.37318299999999993 turns=32 duration_ms=49135 -->
I've submitted the diagnosis. The access line to bb03 is down and the routing failover has worked, but I couldn't confirm why much of the traffic still fails. That cause is a hypothesis only, so confidence is moderate (0.55).

- **Link outage:** ACC-001 (ce01.custa:eth1 to bb03:eth3, Carrier-A) went down at about 17:44:30 UTC. Both ends report the line down with no errors, so it looks like a physical or carrier fault.
- **Failover:** BGP and IS-IS have reconverged. ce01 now reaches everything through the interlink to ce02 (eth2) and then ce02's own line to bb04. The backbone itself looks healthy, and monitoring raised no alerts.
- **Shared path:** The two lines were meant to be diverse, but they land on adjacent nodes bb03 and bb04. All of ce01's traffic now shares ce02's line and the interlink.
- **Partial loss (hypothesis):** The interlink goes through the switches sw1/sw2.custa-s1, and eth2 is dropping a few packets per interval (tx_dropped 1–16). The config has `no isis hello padding` on that link. My guess is the switches drop full-size or MPLS-labelled frames while small packets pass. I couldn't check the switches because the tools can't reach them.

Recommended next steps:
1. Escalate to Carrier-A for ACC-001.
2. Check MTU and frame handling on sw1/sw2 and the interlink.
3. Review whether the two access lines are really on separate routes.
