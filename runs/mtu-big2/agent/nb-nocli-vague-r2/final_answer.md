<!-- cost_usd=1.8507466 turns=60 duration_ms=131632 -->
**The customer problem was still ongoing at 14:40:29Z.** The cause is an MTU black hole on the WAN side of **aaa-1 eth2** (active gateway for site aaa, line LINE-0031), starting around **14:38:55Z**. Full-size packets arriving there are silently dropped. Small packets, pings, OSPF and tunnel monitors still pass, so large transfers hang and nothing alerts on it. I submitted the diagnosis with confidence 0.9.

**Evidence**
- **Drops on aaa-1 eth2:** there were no receive drops until about 14:38:55, and they have recurred since.
- **Lost traffic:** during a transfer from bax to aaa, bax-1 sent about 3–4 Mbps into the tunnel and almost none arrived on aaa-1's tunnel. eth2 drops jumped to 1779 and 1246 per 5 s in the same intervals, matching the packet count.
- **Stalled sessions:** sampled TCP flows from bad and bau into aaa show only a single full-size data packet each.
- **Outbound packet size:** hosts at aaa dropped from 1476 to 1376 bytes towards bab and bak, which implies an effective WAN MTU of about 1400. NetBox records 1500.

I couldn't read the running MTU, so the 1400 figure is inferred. I also can't tell whether the limit is on aaa-1 itself or on the ISP's side. The ticket doesn't name users or applications, so the link to it rests on symptoms and timing.

**What to do**
1. Run `ip link show eth2` on aaa-1. If it shows less than 1500, restore it and find out what changed it.
2. If it shows 1500, test from remote gateways with don't-fragment pings of increasing size, and raise an MTU fault with the ISP.
3. If a fix will take time, either fail over to aaa-2 (check its MTU and tunnels first) or lower the MTU or clamp TCP MSS on tunnels towards aaa-1.
4. Confirm that the eth2 drops stop and a large transfer into 172.16.2.10 completes.

**Separate follow-ups (not judged to be this fault)**
- Several tunnels on hq-1, aab-1, aab-2 and aac-1 have been down since monitoring began after the gateway restart at about 14:37:30.
- Tunnels to bag-2 and baj-2 are flapping, and those to bak-2 show intermittent loss.
- The 14:38 HA role-change alerts come from that restart.
- hq-1 was already logging brownouts on eth2 before this fault began.
