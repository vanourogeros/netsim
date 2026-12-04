<!-- cost_usd=0.9981333999999998 turns=34 duration_ms=59605 -->
**The cause is a blackhole route on `hq-1` for `172.16.3.0/25`, and it was still in place at 14:46:44 UTC.**

**What's wrong**
- `hq-1`, the HQ primary gateway, has a kernel route marking `172.16.3.0/25` as unreachable.
- It overrides the correct OSPF route for `172.16.3.0/24` to site `aab`, because it is more specific.
- Traffic that `hq-1` forwards to `172.16.3.0–127` is dropped. `172.16.3.128–255` and other sites follow normal routes, which fits "some users, not others".
- It appeared at about 14:44:44, roughly two minutes before the ticket was opened.
- The route isn't in the intended or running FRR config, so it was added outside FRR. I saw no log showing who or what added it.
- `hq-2` and `aab-1` don't have it.

**Not confirmed**
- The ticket names neither the server nor the users. I've inferred a server on the HQ LAN (such as `172.16.1.10`) and users at site `aab`, so please check both with the customer.
- Flow samples fit replies being lost at `hq-1`, but they don't prove the drop on their own. The main evidence is the routing table.

**What to do**
1. On `hq-1`, check with `ip route show 172.16.3.0/25`, then remove it with `ip route del blackhole 172.16.3.0/25`.
2. Test both directions between the HQ server and a host such as `172.16.3.10`.
3. Find what added the route (audit logs, shell history, automation) so it doesn't come back.
4. If you can't remove it quickly, consider a controlled failover to `hq-2`, after checking that it brings up its OSPF neighbours as master.

**Separate from this ticket:** many tunnel-down alerts involve secondary (`-2`) gateways. This may be normal standby behaviour, but I didn't verify it. They don't explain the blackhole route.

I submitted the diagnosis with confidence 0.93. I made no changes to any device.
