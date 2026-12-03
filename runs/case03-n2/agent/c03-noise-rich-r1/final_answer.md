<!-- cost_usd=0.45046 turns=31 duration_ms=45190 -->
**Site aab is currently cut off from the other sites, and the problem is still ongoing.** "aab-2 became master" is only a symptom. I found three faults, and nothing has been changed on any device.

| # | Device | Fault | State |
|---|---|---|---|
| 1 | aab-1 (primary) | An OSPF route filter, `ip protocol ospf route-map RM-OSPF-IN` (deny all), leaves 21 OSPF routes in the RIB and **0 in the FIB**. It took effect around 14:36:40, and aab-1 is the current master. | **Active, causing the outage now** |
| 2 | aab-2 (secondary) | `ospfd` died at 14:35:52 and two automatic restarts failed. watchfrr will retry about 105 s after 14:37:17. | Still down |
| 3 | aab-1 | It has restarted completely three times, going down around 14:34:45, 14:35:25 and 14:36:05 and taking about 17 s each time. No orderly shutdown is logged. | May recur; cause unknown |

**How it fits together**
- Each aab-1 restart moved mastership to aab-2, and aab-1 took it back a few seconds after coming up. The ticket opened during the third of these failovers.
- During that third failover (14:36:11–14:36:26), aab-2 had no OSPF, and probes to and from host3 were 100% lost.
- Since about 14:36:45, probes between host3 and host1 have again been 100% lost, this time because of the filter on aab-1. aab-1's OSPF neighbours show Full, so adjacency checks alone will look healthy.

**What to do, in order**
1. **Remove the filter on aab-1** from both the running and central intended config, otherwise it may be pushed back. Then check that OSPF routes reach the FIB and probes recover. Find out who added it.
2. **Repair `ospfd` on aab-2** while it is backup. The restart script reports "pid 33 not running", so check for stale pid or socket files and any crash dumps.
3. **Investigate the aab-1 restarts** using power/PDU, console or hypervisor logs and crash dumps.
4. **Don't fail over to aab-2 until its OSPF is healthy.** After that, consider keeping it as master until aab-1 is stable.

**Lower priority:** both gateways log `/var/log` disk-usage warnings and "nf_conntrack expectation table full", and aab-2 logged a DHCP "no free leases". I didn't establish any link between these and the outage.

I submitted the diagnosis with status **ongoing** and confidence 0.9. The three faults are well supported by logs, metrics or live router output. What I couldn't determine is why aab-1 restarts or who introduced the filter; a search of its recent logs for "config" at notice severity or higher found nothing.
