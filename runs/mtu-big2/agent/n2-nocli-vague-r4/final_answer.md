<!-- cost_usd=1.8868095000000003 turns=73 duration_ms=171229 -->
**Diagnosis submitted (confidence about 0.78): full-size packets arriving at aaa-1's WAN port are being dropped, while small ones get through.** aaa-1 is the active gateway for site aaa (eth2, LINE-0031, 198.18.3.2). It was still happening at 14:40:27Z.

**Why this fits the ticket:** connections into site aaa (172.16.2.0/24) can open, then hang once bulk data is sent. Bulk UDP is lost, while other paths keep working.

**Evidence**
- **Whole stream lost:** bax-1 sent a UDP stream to aaa. aaa-1 counted 1779 and then 1246 receive drops on eth2, matching bax-1's extra packets almost one for one. None of it appeared on the tunnel to bax-1.
- **Stalled uploads:** bursts of 13–16 drops line up in time with attempted uploads from bad-1, bam-1 and bau-1. This link rests on timing and sparse flow samples.
- **Monitoring misses it:** tunnel monitors and line probes toward aaa-1 look healthy, probably because they use small packets.
- **Onset:** the first drops were around 14:38:57Z. Telemetry only starts around 14:37–14:38, so it could have begun earlier.

**Not yet proven:** whether the cause is a lowered MTU on aaa-1, a size-based filter there, or the ISP handoff. I couldn't read the running interface settings, and I don't know the exact size threshold.

**Next steps**
1. On aaa-1, check the running MTU on eth2 and the GRE tunnels (should be 1500 and 1476), plus any ingress filter or policer.
2. From another active gateway, ping aaa-1 with don't-fragment set at increasing sizes, using hq-1 as a control.
3. Fix the MTU or filter. If aaa-1 is clean, take the results to the ISP for LINE-0031.
4. If the fix will take a while, consider failing over to aaa-2, after confirming it passes full-size packets.

**Separate follow-ups, not judged to cause this ticket**
- The WAN ports on standby units bag-2 and baj-2 drop for about 10 s roughly every 45 s.
- Standby unit bak-2 has a lossy WAN link.
- Several tunnels, mostly to standby units, are down or lossy.
- FRR and keepalived restarted across this customer's gateways around 14:37:30–14:37:45. Since the customer says they changed nothing, check whether that was maintenance on our side.
