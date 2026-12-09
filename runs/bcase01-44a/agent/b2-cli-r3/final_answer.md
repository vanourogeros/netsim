<!-- cost_usd=0.5010077000000001 turns=33 duration_ms=54595 -->
I submitted the diagnosis, but I'm only about 50% confident. The line outage is confirmed, but I could not pin down why failover is incomplete.

- **Line down:** The Carrier-A access line ce01.custa:eth1 to bb14:eth3 (ACC-001) went down at 19:00:15Z. ce01 logged the IS-IS adjacency to bb14 dropping, and bb14 logged "Network is down" on eth3. I couldn't find the physical cause. The line is still down.
- **Failover:** ce01 is now sending everything over the interlink to ce02, then out ce02's line to bb21 (ACC-002). That path carries about 20–25 Mbps in each direction. I saw no errors or drops on bb14, bb21 or ce02.
- **Unstable at pickup:**
  - The LDP session between ce01 and ce02 was only 4 s old and had dropped to 0 at 19:02:10Z.
  - Several of ce01's BGP routes to the customer's other prefixes were only 5 s old.
  - ce01's routes via the interlink carry no MPLS labels, so it depends on ce02 to push them.
  - This fits "some traffic passes, much doesn't", but it is one snapshot and I couldn't confirm it.
- **Shared route not confirmed:** NetBox shows separate cables for the two lines, so I found no evidence they share a path. Both are with Carrier-A, so a shared fibre or duct is worth asking them about.

**Recommended next steps:**
- Raise a ticket with Carrier-A on ACC-001, including whether the two lines share a path.
- Re-check ce01 and ce02 in a few minutes for stable LDP and BGP.
- If only large packets fail, test the interlink MTU with don't-fragment pings. Both ends have "no isis hello padding" and an IS-IS LSP MTU of 1400, which could be a factor.
- Watch ce02's line to bb21 for saturation while it carries all the traffic.

I also noted that FRR restarted on both CEs at about 18:58:35Z, shortly before the outage. The cause is unknown.
