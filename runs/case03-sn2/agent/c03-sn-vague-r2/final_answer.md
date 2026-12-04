<!-- cost_usd=0.5993381 turns=39 duration_ms=65060 -->
**The problem is still ongoing, even though the ticket says things are fine again.** At 14:29:37 UTC, site **aab** (172.16.3.0/24) had no site-to-site connectivity. I submitted the diagnosis as ongoing, with confidence 0.9.

## What happened (UTC)
| Time | Event |
|---|---|
| about 14:27:07, 14:27:47, 14:28:27 | **aab-1** (primary gateway) went silent and restarted three times. Services were back at 14:27:22, 14:28:02 and 14:28:42. Each time the backup, aab-2, took over and then handed back. |
| 14:28:12 | **ospfd on aab-2 crashed.** Restarts failed at 14:28:17 and 14:29:22. |
| about 14:28:30–14:28:50 | Total loss in the host1 and host2 probes to aab, because aab-2 took over without OSPF. |
| 14:29:00–14:29:05 | **OSPF routes on aab-1 dropped out of the forwarding table** (117 to 0). |
| about 14:29:10 to now | 100% loss in the host1 and host2 probes to aab. |

## Why it is down now
aab-1 is the active gateway and its OSPF neighbours show Full, but it has this filter:

```
route-map RM-OSPF-IN deny 10
ip protocol ospf route-map RM-OSPF-IN
```

It blocks all 123 OSPF routes from being installed. The same lines are in the centrally held config, and aaa-1's config doesn't have them. I found no log showing who added them or when.

## What to do, in order
1. **Remove both lines on aab-1.** Check that the OSPF routes return and that 172.16.3.10 answers probes.
2. **Remove them from the central config too**, so a push or restart doesn't bring them back. Find out where the change came from.
3. **Don't fail over to aab-2** until its ospfd is fixed. Then find out why it crashed and won't restart.
4. **Investigate the aab-1 restarts** (power, hardware, console and crash logs). There has been none since 14:28:42, but that is too short to call it stable. Once aab-2 is healthy, consider delaying or preventing aab-1 from taking the active role back automatically.
5. **Update the customer** that the fault is still present, and monitor aab for at least 30 minutes after the fixes.

## Limits
- Telemetry starts around 14:26:30, so I can't assess any interruptions earlier today.
- I don't know what caused the aab-1 restarts. I inferred them from the gaps in logs and metrics and the full service start-up after each one.
- I saw no comparable fault at other sites, but I didn't check every site in detail.
- Side issues: `/var/log` is at 89% on aab-1 and 87% on aab-2, and aab-1 logged one DHCP "no free leases" message at 14:28:53.
