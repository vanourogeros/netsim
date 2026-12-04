<!-- cost_usd=0.7619925 turns=40 duration_ms=59932 -->
## Ticket: HQ can't reach 172.16.3.10 (site aab)

**Cause:** `hq-1`, the current HQ VRRP master, has a blackhole route in its kernel table: `172.16.3.0/25 unreachable (blackhole)`. It is more specific than the correct OSPF route (`172.16.3.0/24` via `gre5` to `aab-1`), so `hq-1` drops traffic to 172.16.3.0–127, including the file server.

**Still ongoing:** yes, as of 14:46:44Z. The route was still installed, and HQ was still sending pings to the server at 14:46:29Z.

**Evidence**
- **Start time:** about 14:44:44Z. The route's age matches, and the kernel route count on `hq-1` went from 1 to 2 between 14:44:43 and 14:44:48. Traffic received on `gre5` dropped sharply at the same time.
- **Other sites:** they still reach the server. `aaa-1` has only the normal /24 route, and `hq-2` doesn't have the blackhole.
- **Routing:** OSPF between `hq-1` and `aab-1` is healthy.
- **Origin:** the route isn't in FRR's running config, so something outside FRR added it. I found no log showing who or what did.

**Next steps**
1. On `hq-1`, check with `ip route show 172.16.3.0/25`, then remove it with `ip route del blackhole 172.16.3.0/25`.
2. Confirm 172.16.3.10 now routes via `gre5`, and have an HQ user test access.
3. Check shell and auth history, automation and scripts around 14:44:44Z so it doesn't get re-added. Also check `hq-2` for a scripted or saved copy before relying on failover.

**Separate from this ticket**
- There are many open tunnel-down alerts. Those I saw all involve a secondary gateway and look like standby behaviour, but I didn't verify that.
- The "conntrack table full" messages (`hq-1`, `aaa-2`, `aab-1`) and DHCP "no free leases" on `aab-1` are worth a follow-up.
- `eue-1` has an unrelated ISP outage open since 14:25.

I submitted the diagnosis with confidence 0.97. I made no changes to any device.
