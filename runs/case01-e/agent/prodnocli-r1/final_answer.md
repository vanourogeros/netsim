<!-- cost_usd=0.33617349999999996 turns=29 duration_ms=52398 -->
**Site aaa is still unreachable from HQ as of 08:28:11Z.** OSPF on aaa-1 hasn't recovered since the power outage. The most likely cause is a tunnel MTU mismatch, with aaa-1 lower than its peers. I infer that from the neighbour states, since I couldn't read the running MTU. Confidence is about 0.8.

**Evidence**
- aaa-1 restarted at 08:27:11 and became VRRP master at 08:27:15.
- Its adjacencies were Full before the outage. Since 08:27:17 they have been stuck:

| Adjacency | State on aaa-1 | State on the peer |
|---|---|---|
| aaa-1 ↔ hq-1 (gre1) | ExStart | Exchange/Loading |
| aaa-1 ↔ aab-1 (gre11) | ExStart | ExStart |

- aaa-1 has no OSPF routes in its forwarding table (15 before the outage). hq-1 dropped from 13 to 9.
- The ISP line, tunnels and routing daemons all look healthy, and sampled interface counters show no errors. That fits "the gateway looks fine", because small probes and hellos still get through.
- Only about a minute of data exists since the reboot, but these exchanges normally finish within seconds.

**Next steps**
1. Compare the MTU on aaa-1's gre1, gre3, gre11 and gre12 with the matching interfaces on hq-1, hq-2, aab-1 and aab-2.
2. If they differ, correct aaa-1 and make the setting survive reboots.
3. Confirm the adjacencies reach Full, routes return, and 172.16.1.10 can reach 172.16.2.10.
4. If the MTUs match, capture OSPF database packets on both ends of gre1 and check the underlay for filtering or loss.
5. Don't fail over to aaa-2 without checking it first. It also restarted, and its tunnel MTU is unverified.

I've submitted the diagnosis. I made no changes to any device.
