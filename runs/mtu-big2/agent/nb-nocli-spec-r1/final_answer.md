<!-- cost_usd=0.7857829000000001 turns=44 duration_ms=80814 -->
**Large packets coming into aaa are being dropped on aaa-1's WAN interface, `eth2` (198.18.3.2, LINE-0031), and it was still happening at 14:40:29Z.** I've submitted the diagnosis with confidence 0.8.

**Evidence**
- A UDP test from bax-1 to aaa (14:39:42–49, 1476-byte packets) coincided with `rx_dropped` of 1779 and 1246 on aaa-1 `eth2`. That total of about 3025 matches my estimate of what bax-1 sent above its baseline.
- TCP transfers towards aaa from bad-1 and bau-1 show only a single sampled full-size packet and no sustained delivery.
- Uploads from aaa reach about 21 Mbps. Ping, ACKs and tunnel monitoring pass, so the tunnel to hq-1 shows 0% loss.
- The first drops appear in the 14:38:57 sample. No inbound bulk transfer was seen before then, so the fault may have started earlier.

**Likely cause:** the MTU on aaa-1 `eth2`, or on the ISP side of that link, is below the 1500 bytes recorded in NetBox. I couldn't read the running MTU or filters, so an ingress filter or driver-level drop isn't ruled out.

**Next steps**
1. On aaa-1, run `ip -d -s link show eth2`, check `tc`/nftables rules, and look for changes around or before 14:38:50Z.
2. If the MTU is below 1500, restore it. If it's already 1500, raise it with the ISP and quote the drop counters.
3. Verify with don't-fragment pings of increasing size and a large download, and confirm `rx_dropped` stops rising.
4. If the fix is delayed, consider failing over to aaa-2. It shows no drops, but it's standby and untested under bulk load, so check its path and inbound routing first.

**Separate issue to check:** many WAN tunnel-down alerts opened between 14:39:32 and 14:40:07 across the HQ, aab and district gateways, including aaa's tunnels to bag-2 and baj-2. They look unrelated to this ticket but need their own follow-up.
