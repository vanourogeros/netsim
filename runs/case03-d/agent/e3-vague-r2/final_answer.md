<!-- cost_usd=0.964056 turns=65 duration_ms=108093 -->
## Ticket: network interruptions, site `aab` (172.16.3.0/24)

**The problem is not over.** The customer says it looks fine, but at 09:27:30 UTC the `aab` LAN still couldn't reach the other sites over the overlay. The ticket names no site; I identified `aab` from the telemetry.

### What happened (UTC, today)

| Time | Event |
|---|---|
| ~09:25:00, ~09:25:40, ~09:26:20 | The primary gateway `aab-1` restarted uncleanly three times |
| 09:25:04–09:25:19 and 09:25:44–09:25:59 | The standby `aab-2` took over, then handed back to `aab-1` |
| 09:26:05 | The routing process (`ospfd`) on `aab-2` died, and both restart attempts since have failed |
| 09:26:24–09:26:39 | Third failover, to an `aab-2` with no overlay routing |
| ~09:26:52–09:26:56 | OSPF routes disappeared from `aab-1`'s forwarding table, and traffic fell to background level shortly after |

### Still broken
1. **`aab-1` is active but installs no OSPF routes.** It has 21 in its routing table and none in the forwarding table, even though its neighbours are up. The cause is `ip protocol ospf route-map RM-OSPF-IN`, which points to a deny-all route-map. The same lines are in its **central intended config**, so a reboot or config push won't clear them.
2. **`aab-2` can't act as backup.** `ospfd` is still down.

### What to do, in order
1. Remove the route-map and the line applying it from `aab-1`, both on the device and in the central config. Then check that routes install and that `aab` can reach `hq`, `aaa` and `aac`.
2. Get `ospfd` running on `aab-2` and check its config against the intended one.
3. Investigate the `aab-1` restarts using console or hypervisor logs, power, watchdog and crash dumps. Don't force a failover until steps 1 and 2 are done.
4. Tell the customer it isn't resolved, and keep watching `aab-1` for another restart.

### What I don't know
- **Why `aab-1` restarted.** I saw no crash or shutdown message, and memory was flat. It had been up only about 58 s at the last check, so the loop may not have stopped.
- **Why `ospfd` on `aab-2` won't start.**
- **Who added the route-map, or when.** The timing of its effect comes from route and traffic metrics, not from a change log.

I submitted the diagnosis with confidence 0.85. I made no changes to any device.
