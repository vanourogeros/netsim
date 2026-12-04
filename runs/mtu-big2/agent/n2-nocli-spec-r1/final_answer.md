<!-- cost_usd=0.8230674000000001 turns=41 duration_ms=77176 -->
## Ticket summary: file transfers to site aaa hang

**Finding:** large packets coming into aaa are being dropped on **aaa-1 eth2**, the WAN port of the active gateway (LINE-0031, 198.18.3.2). Treat it as **still ongoing**. Confidence is about 0.85.

**Evidence**
- **Matching counters:** during a bulk send from bax at about 14:39:42–49, bax-1 sent roughly 1,785 and then 1,290 packets per 5 s toward aaa-1. aaa-1 eth2 `rx_dropped` was 1,779 and 1,246 in the matching samples.
- **Data never arrived:** the bax tunnel on aaa-1 stayed at idle level during that send.
- **Matches the symptoms:** pings and other small packets get in, and large uploads from aaa reach about 21.7 Mbps.
- **Still dropping:** smaller bursts continued up to the latest samples (14:40:12–27), consistent with stalled TCP sessions retransmitting.

**Likely cause (inferred):** either the running MTU on aaa-1 eth2 is below the intended 1500, or something on that interface or its ISP handoff drops large inbound packets. I couldn't read the running MTU or filter rules, and found no log entry or alert for a change.

**Start time:** drops first show in the 14:38:52–57 sample. It could have started earlier, because counters only go back to 14:37:47 and I saw no large inbound transfer before about 14:38:51. The 14:37 service restarts may be related, but nothing shows that.

**Next steps**
1. On aaa-1, run `ip -d link show eth2` and check ingress `tc`, nftables and iptables rules. Restore MTU 1500 or remove the offending rule.
2. If the box is clean, send don't-fragment pings of increasing size to 198.18.3.2 to find the size limit, capture on eth2, and open an ISP case for LINE-0031.
3. If the fix will be slow, move aaa to aaa-2, including inbound routing as well as VRRP. Test full-size packets to it first, since that path is unproven.
4. After the fix, repeat downloads from HQ and another site, and check that `rx_dropped` stops rising. My direct evidence comes from other sites, as I saw no bulk HQ-to-aaa transfer in the flow samples.

**Separate issues to follow up:** tunnels to bag-2 and baj-2 are down (open alerts), and there was another batch of tunnel-down alerts at 14:39:32. aaa-1, aaa-2 and hq-1 also log occasional "conntrack table full" messages. I didn't investigate the tunnel alerts, and none of these explains the matched drops above.

I've submitted the diagnosis. Nothing was changed on any device.
