<!-- cost_usd=0.7569724000000001 turns=50 duration_ms=99721 -->
**The problem isn't over.** The ticket says things seem fine now, but as of 10:59:38Z site **aab** is still impaired and has no working redundancy. The ticket names no site, so I inferred aab from the telemetry; please confirm that with the customer.

| Device | Fault | State at 10:59:38Z |
|---|---|---|
| **aab-1** (primary) | Rebooted at about 10:57:22, 10:58:02 and 10:58:42, each failure moving VRRP to aab-2 and back | VRRP master with 26 OSPF neighbours Full, but **none of its OSPF routes have been in the forwarding table since about 10:59:07** |
| **aab-2** (standby) | `ospfd` died at 10:58:13, and restarts failed at 10:58:18 and 10:59:23 | **Still down**, so it can't route if it takes over |

Since about 10:59:11 the LAN host at aab has been receiving only about half as many packets as it sends.

**What to do, in order**
1. Repair `ospfd` on aab-2 and confirm it stays up.
2. Then move VRRP mastership to aab-2 and stop aab-1 from preempting. Don't fail over before step 1.
3. Capture logs and console output from aab-1, then have its power, hardware and kernel checked.
4. Verify traffic from the aab LAN to other sites over several 40-second cycles before closing.
5. Tell the customer the problem is ongoing.

**Not established**
- Why aab-1 is rebooting; I saw no shutdown or crash message.
- Why its routes aren't being installed this time. It hasn't rebooted again, although they dropped at about the point where earlier failures began.
- Whether there were interruptions earlier today, since logs and most telemetry only go back to about 10:56.

**Separate issues:** the ISP lines on the secondary gateways bag-2 (LINE-0201) and baj-2 (LINE-0251) drop for about 10 seconds every 45–50 seconds and need their own ISP ticket. I didn't investigate the batch of tunnel-down alerts around 10:58:22 on other sites.

I submitted the diagnosis with confidence 0.75. I made no changes to any device.
