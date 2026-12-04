<!-- cost_usd=0.7296308 turns=40 duration_ms=77782 -->
**The problem was still present at the last sample (10:53:05 UTC).** The likely cause is an MTU mismatch on aaa-1's tunnels after the power outage, but I couldn't read the running MTU to confirm it. I put my confidence at about 0.72.

**What I saw**
- aaa-1 restarted around 10:52:07 and became VRRP master. All 26 of its OSPF neighbours are stuck in ExStart, so 172.16.2.0/24 can't be exchanged with HQ or other sites.
- hq-1 shows aaa-1 in Exchange/Loading, while its other 26 neighbours are Full. The other 25 aaa-1 peers are in ExStart. This puts the fault on aaa-1.
- This pattern fits aaa-1 having a smaller tunnel MTU than its peers and rejecting their database description packets.
- The gateway can look healthy because the tunnels are up, neighbours are listed and there are no interface errors.
- Only about a minute has passed since the restart. After the 10:50:36 boot, though, adjacencies were back within seconds.

**What to do**
1. Compare `ip -d link show gre1` and `show ip ospf interface gre1` on aaa-1 and hq-1. Check gre11 against aab-1 as well.
2. If needed, run a short `debug ospf packet dd` on aaa-1 and look for an "interface MTU" rejection.
3. Restore the correct MTU on all aaa-1 GRE tunnels and make it persist across reboots.
4. If the MTUs match, check for a local filter dropping inbound OSPF, and compare the running FRR config with the intended one.
5. Check aaa-2's MTU before using it as a failover workaround.
6. Confirm adjacencies reach Full and that 172.16.1.0/24 can reach 172.16.2.10.

**Separate from this ticket as far as I can tell:** the aaa gateways log WAN brownouts, full connection-tracking tables and NTP offset and disk warnings. aaa-2 also reports DHCP "no free leases". The OSPF "over-advertised route" messages appear across many devices, including before the restarts. Several tunnel-down alerts at other sites are still open and worth a separate look.

I submitted the diagnosis.
