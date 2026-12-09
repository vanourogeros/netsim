<!-- cost_usd=0.3861592999999999 turns=32 duration_ms=50369 -->
I found the link failure but not the cause of the partial loss, so the diagnosis is submitted at low confidence (0.4).

**What I found**
- **Carrier line down:** ACC-001 (ce01:eth1 to bb14:eth3, Carrier-A) went down at 19:00:15Z. bb14 and ce01 both dropped the IS-IS adjacency, and ce01 eth1 has been down since.
- **Failover is working:** Traffic moved to the ce01–ce02 interlink and out through ce02 to bb21. IS-IS, LDP and the BGP sessions to bb01–bb03 all stayed up. The interlink and the bb21 uplink show no errors, only a few drops and some queue backlog during bursts of 20+ Mbps.

**What I could not determine**
- **Partial loss:** I found no explanation for the "much of the traffic doesn't pass" symptom. A shared failure behind the two supposedly different lines is possible but unproven. An MTU problem on the interlink is also possible, since it has "no isis hello padding". The flow data showed 1500-byte packets crossing it, which argues against that.
- **Telemetry gaps:** Flow sampling returned no records between 172.20.1.0/24 and 172.21.1.0/24, so I couldn't check loss on the actual inter-site flows. FRR restarted on many devices around 18:58, so there is little history.

**For the engineer on duty**
1. Escalate ACC-001 to Carrier-A and ask for the physical route. Check whether it shares ducts or equipment with ACC-002 (ce02 to bb21).
2. Run the checks I couldn't, since I can't run CLI commands here:
   - The route to 172.21.1.0/24 on ce01.
   - Large pings with the DF bit set across the interlink and to the remote site.
   - IS-IS neighbours, LDP bindings and the BGP route for 172.21.1.0/24 on ce01 and ce02.
3. Check whether the backup path hits a bandwidth limit at the 20+ Mbps bursts.
