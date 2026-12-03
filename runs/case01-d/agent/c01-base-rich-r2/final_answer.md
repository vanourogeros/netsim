<!-- cost_usd=0.2792669 turns=25 duration_ms=35346 -->
Diagnosis submitted: `aaa-1`'s tunnels came back from the power outage with the wrong MTU, and I'm now writing up the short answer for you.

**Site aaa is still unreachable (ongoing).** `aaa-1`'s tunnels `gre1`, `gre3`, `gre11` and `gre12` came up with MTU 1400 after the restart. The peer ends I checked on `hq-1` use 1476.

**Evidence**
- OSPF on `aaa-1` is stuck in ExStart with `hq-1` and `aab-1`; `hq-1` shows Exchange for the same adjacency.
- `aaa-1` repeatedly logs `Neighbor ... MTU 1476 is larger than ... MTU 1400`.
- `aaa-1` has no routes to remote sites, and `hq-1` has no route to 172.16.2.0/24.
- Probes to and from `host2` show 100% loss from the 13:57:00 bucket onward, while probes between the other sites show no loss.
- Both adjacencies reached Full after the earlier 13:55 startup, before the outage, with no MTU warnings.

**Why the gateway looks fine:** `aaa-1` is VRRP master, its interfaces are up and the tunnel monitor reports the tunnels up. `aaa-2` is backup, and its passive OSPF on the tunnels matches its intended configuration. The central config for `aaa-1` also lists the tunnels as passive, but the running config on this active node doesn't. I read that as normal active/standby behaviour, though I didn't confirm how it gets toggled.

**What to do**
1. On `aaa-1`, run `ip link set dev <tunnel> mtu 1476` for `gre1`, `gre3`, `gre11` and `gre12`. I couldn't make changes myself.
2. Check that OSPF reaches Full on `gre1` and `gre11`, that `hq-1` learns 172.16.2.0/24, and that 172.16.1.0/24 can reach 172.16.2.10.
3. Find where boot-time tunnel provisioning on `aaa-1` sets 1400 and fix it, or the fault may return at the next reboot. I haven't identified that source.
4. Add alerts for tunnel MTU drift and for OSPF neighbours that aren't Full.

I put confidence in the diagnosis at 0.95.
