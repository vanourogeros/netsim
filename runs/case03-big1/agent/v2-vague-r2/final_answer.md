<!-- cost_usd=0.8470224 turns=59 duration_ms=110065 -->
## Ticket: network interruptions today

**The problem isn't safely over, despite the customer saying it seems fine.** The ticket names no site. I've attributed it to **site aab** based on timing and impact, so please confirm that with the customer. Confidence is about 0.75.

### What happened
| Time (UTC, approx.) | Event |
|---|---|
| 10:57:22 | Primary gateway aab-1 reboots; aab-2 had taken over at 10:57:11, and aab-1 takes back at 10:57:27 |
| 10:58:02 | aab-1 reboots again; aab-2 had taken over at 10:57:51, and aab-1 takes back at 10:58:07 |
| 10:58:13 | The routing process (`ospfd`) on standby aab-2 dies |
| 10:58:42 | Third aab-1 reboot; aab-2 had taken over at 10:58:31 without OSPF routes, so the site was probably cut off from the WAN until about 10:58:47 or slightly after |

The cause of the aab-1 reboots is unknown. The restart messages suggest unclean stops, but I found no log explaining them. I also found no logged reason for the `ospfd` crash.

### Current state (10:59:38)
- **aab-1:** it is master with OSPF neighbours up, but had only been up about 56 seconds. The earlier reboots were about 40 seconds apart, so it's too early to call it stable.
- **aab-2:** `ospfd` is still down and two restart attempts have failed. **The site has no working backup.**

### What to do now
1. **Escalate aab-1:** check power, console or out-of-band logs, crash dumps, hardware, and anything that might be resetting it.
2. **Fix `ospfd` on aab-2:** collect logs and core dumps first, then restart it and check its neighbours and routes.
3. **Don't force a failover to aab-2** until its routing is healthy. After that, consider making it master while aab-1 is investigated.
4. **Keep the ticket open:** watch aab-1 uptime and gateway role changes for at least 30–60 minutes, and tell the customer there's still a risk.

### Separate issue
The internet-facing port (eth2) on the secondary gateways **bag-2** and **baj-2** drops for a few seconds every 45–50 seconds or so. I don't think users are affected, but it weakens redundancy at those sites and should be followed up separately.

I've submitted the diagnosis. I made no changes to any device.
