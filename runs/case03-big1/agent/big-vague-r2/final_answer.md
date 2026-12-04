<!-- cost_usd=1.1389618 turns=55 duration_ms=103939 -->
## Site aab (172.16.3.0/24): the problem is not over

The customer thinks things are fine now, but as of 10:59:38Z they aren't. The ticket doesn't name a site; I picked aab because of its repeated failovers, so please confirm that with the customer.

### What happened
| aab-1 went quiet (approx.) | aab-2 took over | aab-1 booted | aab-1 took back master | Standby routing |
|---|---|---|---|---|
| 10:57:07 | 10:57:11 | 10:57:22 | 10:57:27 | aab-2 had 26 OSPF neighbours |
| 10:57:47 | 10:57:51 | 10:58:02 | 10:58:07 | aab-2 had 26 OSPF neighbours |
| 10:58:27 | 10:58:31 | 10:58:42 | 10:58:47 | **aab-2 had none, so no inter-site routing** |

aab-1 rebooted three times, after about 40 days of uptime before the first. I saw no shutdown messages, only stale pid files, so it looks like a crash or power loss. **The cause is unknown.**

### What is still wrong
1. **aab-1 is master but installs none of its OSPF routes.** All 26 neighbours are up, but 0 of 267 routes are in the forwarding table because of `route-map RM-OSPF-IN deny 10`. Only the default route to the ISP is left for reaching other sites.
   - Since about 10:59:07–10:59:12, traffic sent to the LAN has halved while traffic received from it is unchanged. I infer that traffic between this site and others is failing in at least one direction; I didn't test it end to end.
   - The route-map is in the central intended config as well as the running one. I found no log showing when it was added.
2. **`ospfd` on the standby, aab-2, has been down since 10:58:13.** Restarts failed at 10:58:18 and 10:59:23, so there is no working failover.

### What to do, in order
1. Check who owns the route-map, then remove it from aab-1 **and** the central config. Confirm routes install and test from the aab LAN to HQ and other sites.
2. Fix `ospfd` on aab-2.
3. Investigate the aab-1 reboots (power, hardware, console and crash logs). Until aab-2 is fixed, another reboot means site aab loses inter-site connectivity.
4. Consider a VRRP preempt delay and routing health tracking, plus alerts for reboots and for OSPF routes that aren't installed.
5. Tell the customer the issue is still open.

I submitted the diagnosis with confidence 0.82. Warnings seen across many devices, such as full connection-tracking tables, NTP offset and disk space, I didn't link to this ticket. The "no free DHCP leases" messages on the aab LAN are worth a separate check.
