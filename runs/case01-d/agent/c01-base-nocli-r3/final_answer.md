<!-- cost_usd=0.2883484 turns=25 duration_ms=37893 -->
I've submitted the diagnosis and it was accepted; now I'm writing up the short summary for you.

**Status: the problem is still ongoing.** Site aaa (172.16.2.0/24) can't be reached because `aaa-1` has a tunnel MTU mismatch after the power outage.

**What happened**
- **Outage:** `aaa-1` was down from about 13:56:30 to 13:56:52Z, and `aaa-2` restarted at about 13:57:02Z.
- **Mismatch:** after the restart, `aaa-1` logs show `gre1` (to `hq-1`) and `gre11` (to `aab-1`) at MTU 1400, while the neighbours use 1476. The warnings repeat every 5 s up to 13:57:48Z.
- **OSPF stuck:** the adjacencies are in ExStart on `aaa-1` and `aab-1`, and in Exchange on `hq-1`. Both of `aaa-1`'s adjacencies were Full before the outage.
- **Impact:** OSPF routes in `aaa-1`'s forwarding table dropped from 15 to 0. Probes from `host1` to `host2` have shown 100% loss since 13:56:40Z.

**Why the gateway looks fine:** the daemons are up, the tunnel monitors report up, and `aaa-1` is VRRP master again.

**What to do**
1. Set MTU 1476 on `gre1` and `gre11` on `aaa-1`, for example `ip link set dev gre1 mtu 1476`.
2. Make the setting persistent, and find out why the tunnels came up at 1400.
3. Check `gre3` and `gre12` on `aaa-1`, and `gre2`, `gre4`, `gre13` and `gre14` on `aaa-2`. I couldn't read their MTU, and a bad value on `aaa-2` could break a failover.
4. Confirm that OSPF reaches Full, the routes return and the `host1`–`host2` probes recover.

Don't use `ip ospf mtu-ignore` as the permanent fix, since it only hides the mismatch.

**Confidence: 0.95.** The 1476 target comes from the neighbours' logged MTU; the intended configuration I retrieved doesn't specify one. I made no changes to any device.
