<!-- cost_usd=0.636126 turns=42 duration_ms=76863 -->
I've submitted the diagnosis. The line failure is clear, but I haven't found why transfers stall, so that part is a hypothesis.

**What's wrong:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) is down and was flapping.
- IS-IS between ce01 and bb03 dropped at 00:32:15Z, recovered at 00:34:20Z and dropped again at 00:35:20Z.
- The ce01 BGP sessions to bb01 and bb02 also dropped and recovered in that window, now over the backup path.
- Zabbix has the link-down open on both ends.
- The problem is still present as of 00:37Z.

**Why transfers stall:** All site-1 traffic now goes through the interlink from ce01 to ce02 and then the single ce02 line to bb04. ce01's interlink port (eth2) has been dropping outbound packets since the failover. The drops come in bursts, while the port is only carrying 1–7 Mbps on a 10G link. That fits bulk transfers stalling while small tests pass. I couldn't find what causes the drops. MTUs are consistent at 1600, and the backbone links show no errors.

**What I couldn't confirm:**
- **Diverse routing:** The optical service trails failed to compute, so I couldn't check whether the "diverse" lines share a route. All three lines are with the same carrier, Carrier-A. The optical services I could read were all up.
- **Cause of the discards:** I didn't find it. A rate limit, QoS setting or firewall or MTU-clamp issue on the failover path is the likely place to look.

**Next steps for the engineer on duty:**
1. Raise ACC-001 with Carrier-A and ask for their route and shared-risk details for all three lines.
2. Check the QoS, shaper and policer settings on ce01 eth2 and ce02 eth1.
3. Run large don't-fragment pings along ce01, ce02, bb04, bb06 to ce03, to see whether big packets are being dropped.

I noticed several long-open BGP peer-down alarms on other customer routers. They're unrelated to this ticket.
