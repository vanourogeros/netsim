<!-- cost_usd=0.5129497000000001 turns=39 duration_ms=60771 -->
## Ticket: aab-2 became VRRP master

**The problem is still ongoing: site aab has lost connectivity to the other sites.** I submitted the diagnosis with confidence 0.9.

### What happened (UTC, 2026-12-03)

| Time | Event |
|---|---|
| ~14:03:30–14:05:09 | aab-1 (primary) went silent and cold-started three times (back at 14:03:45, 14:04:25 and 14:05:05). aab-2 took master each time, and aab-1 took it back after booting. This is what raised the ticket. |
| 14:04:35 | `ospfd` died on aab-2 (standby). Restarts failed at 14:04:41 and 14:05:41, and it's still down. |
| ~14:05:25 | aab-1's OSPF routes disappeared from its forwarding table (15 → 0). |
| ~14:05:40 onward | Probes to and from host3 show 100% loss in the latest samples. |

### Causes

1. **aab-1 is blocking its own routes (the current outage).** It has `route-map RM-OSPF-IN deny 10` applied with `ip protocol ospf route-map RM-OSPF-IN`. OSPF neighbors stay Full, but none of the learned routes are installed. aab-1 is currently VRRP master.
2. **aab-1 restarted repeatedly (the ticket trigger).** Telemetry doesn't show whether it was power, the hypervisor or a crash. I've seen no further restart since 14:05:05, but that's under a minute of data.
3. **aab-2 can't act as backup.** With `ospfd` down, it has no routes to other sites.

### Recommended actions, in order
1. **Remove the route-map on aab-1** from both the running and central configs, since the central copy contains it too. Then check that OSPF routes show `>*` and that probes to host3 recover.
2. **Don't fail over to aab-2 yet.** First find out why `ospfd` won't start, restart it, and verify its neighbors and routes.
3. **Investigate the aab-1 restarts** through console, crash, power and hypervisor logs. Once aab-2 is healthy, consider keeping aab-1 demoted until it proves stable.
4. **Trace who added the route-map.** I found no log entry mentioning it.
5. **Check the central configs before pushing them.** For aab-1, aab-2 and aaa-1 they show `ip ospf passive` on the tunnel interfaces. The running configs on aab-1 and aaa-1 don't have it, and pushing it could break OSPF adjacencies.

I made no changes to any device.
