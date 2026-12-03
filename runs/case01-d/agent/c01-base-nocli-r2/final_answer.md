<!-- cost_usd=0.3235118 turns=19 duration_ms=30804 -->
Diagnosis is submitted and accepted; I'm now writing up the short answer for the duty engineer.

**Site aaa is still unreachable (as of 13:57:50Z) because of a tunnel MTU mismatch on aaa-1.**

- **Trigger:** After the power outage, aaa-1 was back at about 13:56:52Z and became VRRP master again.
- **Fault:** aaa-1 logs show MTU 1400 on gre1 (to hq-1) and gre11 (to aab-1), while both peers use 1476.
- **Effect:** OSPF is stuck in ExStart on aaa-1 and Exchange on hq-1. aaa-1 has no OSPF routes in its forwarding table, down from 15 before the outage.
- **Impact:** Probes between aaa and HQ, aab and aac show 100% loss in both directions.
- **Why the gateway looks fine:** Its WAN line probes and tunnel monitors are up.

**Next steps**
1. Restore MTU 1476 on aaa-1's tunnels (gre1, gre3, gre11, gre12).
2. Find what set it to 1400 at restart and fix that, so it survives another power cycle.
3. Check the tunnel MTUs on aaa-2, which also restarted, before relying on it for failover.
4. Confirm OSPF reaches Full, the routes return, and 172.16.1.0/24 can reach 172.16.2.0/24.

I couldn't verify the running MTU on gre3, gre12 or any aaa-2 tunnel from the available data. I made no changes to any device.
