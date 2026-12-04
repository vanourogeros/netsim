<!-- cost_usd=0.558499 turns=45 duration_ms=75692 -->
**Site aaa still can't be reached from HQ as of the last sample (08:28:07Z).** The likely cause is a tunnel MTU mismatch on aaa-1 after the power outage, leaving OSPF unable to finish forming its neighbour relationships. I inferred this from the neighbour states; I couldn't read any MTU values. I submitted the diagnosis with confidence 0.82.

**Evidence**
- **Before the outage:** by 08:26:12, aaa-1's neighbours hq-1 and aab-1 were Full and it had 15 OSPF routes installed.
- **Restart:** aaa-1's services came back at 08:27:11, and it became VRRP master again at 08:27:15.
- **Since 08:27:17:**

| Adjacency | aaa-1 shows | Peer shows |
|---|---|---|
| aaa-1 to hq-1 (gre1) | ExStart | Exchange/Loading |
| aaa-1 to aab-1 (gre11) | ExStart | ExStart |

- **Routing impact:** aaa-1 has no OSPF routes installed, so there is no SD-WAN route between 172.16.1.0/24 and 172.16.2.0/24.
- **Why MTU:** aaa-1 appears not to accept database description packets from either peer, although hellos get through. A lower MTU on aaa-1's tunnels would produce exactly this pattern.
- **What looks healthy:** the ISP line probes, tunnel monitors, IPsec (IKE) sessions and routing daemons on aaa-1 are all up. That is why the gateway "looks fine".

**Next steps**
1. On aaa-1, run `ip -d link show` and `show ip ospf interface` for gre1, gre3, gre11 and gre12. Compare with gre1 and gre3 on hq-1 and hq-2, and gre11 on aab-1.
2. Correct the MTU and make it persist across reboots. Then check that the neighbours reach Full, both sites learn each other's routes, and 172.16.2.10 answers from HQ.
3. Check aaa-2's tunnel MTUs **before** any failover to it, since it also restarted.
4. If the MTUs match, capture OSPF traffic on gre1 and gre11 and check for firewall rules or loss affecting those packets.
5. Use `ip ospf mtu-ignore` only as a temporary workaround.

**Caveat:** there was only about 50 seconds of data after the adjacencies restarted. Normal convergence earlier took seconds, but re-check the neighbour state before acting.

The logs also show unrelated issues worth a separate look, including full connection-tracking tables, `/var/log` at 80–88%, NTP offset warnings and DHCP "no free leases" messages.
