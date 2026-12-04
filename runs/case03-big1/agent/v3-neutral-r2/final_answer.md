<!-- cost_usd=1.1396422999999998 turns=72 duration_ms=121011 -->
**The problem is still present (as of 10:59:38Z).** The ticket doesn't name a site. The telemetry points to **site aab** (172.16.3.0/24), so please confirm that with the customer. Diagnosis submitted with confidence 0.75.

## What's wrong at aab

| # | Fault | Evidence | Effect |
|---|---|---|---|
| 1 | **aab-1 (primary) keeps rebooting** | Uptime reset at about 10:57:22, 10:58:02 and 10:58:42. Leftover pid files suggest a hard reset or crash; the cause is unknown. | VRRP fails over to aab-2 and back each time. These are the short interruptions. |
| 2 | **aab-2 (standby) has no routing daemon** | `ospfd` died at 10:58:13, and restarts at 10:58:18 and 10:59:23 failed. | The 10:58:31–47 takeover had no overlay routing, and neither will the next one unless it's fixed. |
| 3 | **aab-1 blocks all its OSPF routes** | `route-map RM-OSPF-IN deny 10` is in both the running and central config. It has 267 OSPF routes and installs none. | While aab-1 is master, traffic to other sites, including HQ, should fail. |

aab-1 has been master since 10:58:47 with OSPF neighbours up, so it can look healthy. It had only been up 55 s, so I can't say the reboots have stopped. The impact of fault 3 comes from the routing table; I had no end-to-end test.

## What to do, in order
1. **Remove the route filter on aab-1**, both on the device and in the central config. Check why it was added (I found no record), then test aab to HQ.
2. **Get `ospfd` running on aab-2** and find out why it exited and won't restart.
3. **Investigate the aab-1 reboots** (console, power, hardware, crash data). Once aab-2 routes properly, stop aab-1 from taking mastership back if it reboots again.
4. **Don't force a failover to aab-2** before its `ospfd` is fixed.
5. **Monitor for at least 30 minutes** after the fixes.

## Separate items
- **Standby ISP lines:** bag-2, baj-2 and bak-2 have brief, repeated line drops. Raise these with the providers.
- **Housekeeping on aab:** the logs also show a full connection-tracking table and high disk use on aab-2, plus DHCP "no free leases" and clock offset warnings on both gateways.
- **Not fully checked:** some other tunnel-down alerts at hq, aaa and other ba* sites, and the alerts on the 10.64.x sites.
