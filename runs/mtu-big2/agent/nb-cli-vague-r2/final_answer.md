<!-- cost_usd=1.1107295 turns=50 duration_ms=91644 -->
I've submitted the diagnosis and I'm now writing up the summary for you.

## Ticket: applications slow or hanging for some users

**Cause (confidence about 0.9):** the WAN interface `eth2` on **aaa-1**, the active gateway at hub site aaa (172.16.2.0/24), is running at **MTU 1400**. NetBox records 1500.

The GRE tunnels over it are still at 1476, so aaa-1 drops full-size packets coming in from remote sites. Small packets such as pings, OSPF hellos and tunnel probes still get through. Things can therefore look healthy while larger transfers stall.

**Still ongoing:** yes, as of 14:40:29Z. The MTU was still 1400 and drops were still being counted.

**Evidence**
- The running config (`show interface`) shows MTU 1400, against 1500 in NetBox.
- Inbound drops on aaa-1 `eth2` start at the 14:38:57 poll, with bursts of 1779 and 1246 at 14:39:47–52. I saw no such drops in the samples from hq-1, aab-1 or bag-2.
- Sampled flows show isolated full-size TCP packets heading to a host at site aaa, which fits stalling transfers. Sampling is 1 in 100, so this only supports the case.
- The change probably happened around 14:38:30, based on a link-up event at 14:38:29. I found no log showing who or what made it.

**What to do**
1. Set aaa-1 `eth2` back to MTU 1500 and make sure it persists.
2. Check that the drops stop, run full-size don't-fragment pings from remote sites to site aaa, and confirm with the customer.
3. If you can't fix it right away, consider failing over to aaa-2, but check its MTU and routing readiness first.
4. Check the change records and the ISP line (LINE-0031), and add an alert for MTU differing from NetBox.

**Separate issues to follow up (not the cause of this ticket, as far as I found)**
- **bag-2:** its WAN link keeps dropping for 10–15 s, about every 45 s. It is a standby gateway.
- **baj-2 and bak-2:** baj-2 raised alerts on all its tunnels (interface counters not checked). bak-2 has intermittent tunnel loss, WAN queue drops and one tunnel interface down.
- **Hard-down tunnels:** several have been down since about 14:38, mostly involving standby or secondary gateways, plus a secondary link from hq-1 to aac-1.
- **Restarts:** routing and failover services on the core gateways started or restarted around 14:37:30–45. Please confirm that was planned, since the customer says nothing changed.
