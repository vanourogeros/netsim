<!-- cost_usd=1.5005242 turns=53 duration_ms=123152 -->
## Diagnosis: large packets are being dropped on aaa-1's WAN line (submitted, confidence 0.9)

**The problem is still ongoing** as of 14:40:29Z, and no alert has fired for it.

**What's wrong:** aaa-1 (site aaa primary gateway), eth2, LINE-0031, drops full-size packets coming in. Small packets still get through, so connections open and then hang. My inference is that the effective MTU on eth2 or the ISP segment is about 1400 instead of 1500. I couldn't read the running MTU.

**Onset:** between about 14:38:28 and 14:38:52Z.

**Evidence:**
- **Receive drops:** aaa-1 eth2 had none before 14:38:52 and has had recurring drops since, peaking at 1779 in 5 s. aaa-2 eth2 shows none.
- **Lost bulk transfer:** at 14:39:46–51, bax-1 sent 3–4 Mbps toward aaa-1 and almost none of it arrived on that tunnel. The eth2 drop count roughly matches the missing packets.
- **Stalled sessions:** transfers into 172.16.2.10 from bad-1 and bau-1 showed a single full-size data packet and no sustained transfer.
- **Smaller packets outbound:** TCP packets from 172.16.2.10 shrank from 1476 to 1376 bytes.

## What to do
1. Check the running MTU on aaa-1 eth2 and its GRE interfaces, and any change made around 14:38:30–14:38:50.
2. If eth2 is below 1500, restore it. If it's correct, run don't-fragment pings both ways on LINE-0031 and open an ISP case.
3. If it can't be fixed quickly, lower the tunnel MTU to 1376 and clamp TCP MSS to about 1336 on both ends of aaa-1's tunnels. Moving traffic to aaa-2 is another option, once you've confirmed its path and the return routing.
4. Verify that drops stop and a large transfer into site aaa completes, then ask users to retest.

## Separate issues to follow up
I didn't show that any of these cause this ticket:
- Several tunnels from hq-1, hq-2, aab-1 and aab-2 to various sites have been down since about 14:38 or earlier.
- The bag-2 and baj-2 WAN lines drop out roughly every 45 s.
- bak-2 has intermittent tunnel loss, and its tunnel to aab-1 is at 100% loss.
- FRR and keepalived restarted across the hq/aa/ba gateways I checked around 14:37.
- hq-1's eth2 had brownouts between 14:30 and 14:35.
