<!-- cost_usd=0.6345045 turns=54 duration_ms=92268 -->
## aab: the VRRP alarm cleared, but the site is still affected (as of 09:27:30Z)

aab-1 is VRRP master again, but **LAN 172.16.3.0/24 has no overlay route to remote sites, and the standby can't take over.** Treat this as a connectivity outage, not just an HA notice.

| # | Problem | Evidence | State |
|---|---|---|---|
| 1 | **aab-1 reset abruptly three times** (caused this ticket) | Uptime reset at about 09:25:12, 09:25:52 and 09:26:32, after about 40 days up. No shutdown messages. aab-2 took over each time, including at 09:26:24. | No further reset so far, but it has only been up 58 s. Cause unknown. |
| 2 | **aab-1 rejects all OSPF routes from its forwarding table** | `route-map RM-OSPF-IN deny 10` is applied with `ip protocol ospf`. It has 21 OSPF routes in the RIB and 0 in the FIB since about 09:26:56. Adjacencies to hq-1 and aaa-1 are still Full. | **Ongoing** |
| 3 | **ospfd is down on standby aab-2** | It died at 09:26:05, and restarts failed at 09:26:11 and 09:27:15. aab-2 carried no host3 traffic during the 09:26:24–09:26:39 failover. | **Ongoing** |

### What to do, in order
1. **Restore routing on aab-1.** Confirm with the change owner, then remove the `ip protocol ospf route-map` line and `RM-OSPF-IN`. Remove them from the central intended config too, or a resync is likely to bring them back. Check that about 15 OSPF routes return to the FIB and that hq and aaa are reachable.
2. **Don't force a failover to aab-2** until its ospfd is fixed.
3. **Fix ospfd on aab-2.** Collect crash and error output before restarting it. watchfrr's next automatic retry was about 105 s away at 09:27:30.
4. **Investigate the aab-1 resets** using console or hypervisor logs, power, crash dumps and hardware checks.
5. **Keep the ticket open** and watch aab-1 uptime and VRRP transitions.

### Limits of this diagnosis
- **Route filter:** I found no log showing who added it or when. The timing comes from the FIB counts, which were normal after each earlier reboot, including just after the last one.
- **Customer impact:** the loss of remote-site access is inferred from the routing state. host3 traffic dropped to background level at the same time, but I saw no end-to-end test.
- **Unknown causes:** telemetry doesn't show why aab-1 reset or why ospfd on aab-2 won't start.

I submitted the diagnosis with confidence 0.85. I changed nothing on the routers. Background items such as NTP offset and `/var/log` at 84% on aab-2 are noted in the submission.
