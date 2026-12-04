<!-- cost_usd=1.3675410000000001 turns=77 duration_ms=157790 -->
**I didn't find the root cause of this ticket.** I submitted the diagnosis with low confidence (0.15). I can't say whether users are still affected.

**What is broken (as of about 14:40:27 UTC)**
- **Overlay tunnels:** 21 tunnels between hq-1, hq-2, aab-1 or aab-2 and various gateways are down at 100% loss. Those I sampled dropped at about 14:38:02.
- **baj-2:** its ISP line (LINE-0251) drops all probes for 10–15 s, repeatedly.
- **bag-2 and bak-2:** bag-2 raised tunnel-down alerts at 14:40:02, and I didn't check its line. bak-2 has intermittent loss on its tunnels, and one is fully down.

**Why this doesn't explain the complaint**
Every down tunnel has a standby gateway on at least one end, and baj-2, bag-2 and bak-2 are standbys too. The active gateways I checked have the expected OSPF neighbours and no sustained tunnel loss. What I can show is reduced failover redundancy, not user impact.

A provider-side loss between specific address pairs is one possible explanation for the down tunnels, but it's unproven. hq-2 and aab-2 also show some of those tunnel interfaces as down, so a gateway-side cause is still possible.

**Limits of this check**
- The ticket names no site or application.
- Telemetry for the hq and aa*/ba* gateways only starts around 14:37:40, so there's no earlier baseline.
- I didn't investigate most other sites.
- An MTU problem isn't ruled out. I saw no "fragmentation needed" messages, but flows are sampled at 1 in 100.
- One large flow query was too big to read here, so I used narrower queries instead.

**Next steps**
1. Ask the customer for affected sites, user IPs, application destinations and when it started. This matters most.
2. From an affected user, run large don't-fragment pings and a TCP transfer to the application.
3. Check the underlay path between the failed pairs (for example 198.18.2.2 and 198.18.12.2), and the running config and interfaces on hq-2 and aab-2.
4. Open a line fault for baj-2, check the lines on bag-2 and bak-2, and avoid failing over to affected standbys until they're healthy.
5. If the affected users are at other sites, look at eue-1 first: its eth2 outage alert has been open since 14:25.
