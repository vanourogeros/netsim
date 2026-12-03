<!-- cost_usd=0.3041775 turns=25 duration_ms=33812 -->
I've submitted the diagnosis and it was accepted; I'm now writing up the short summary for the on-duty engineer.

**Diagnosis: the problem is still ongoing, caused by a tunnel MTU mismatch on `aaa-1`** (confidence 0.96).

**What's wrong**
- After the power outage, `aaa-1` came back at 13:56:52Z with MTU **1400** on `gre1`, `gre3`, `gre11` and `gre12`. The peer tunnels I checked on `hq-1` and `aab-1` use **1476**.
- OSPF with `hq-1` and `aab-1` is stuck during database exchange (ExStart on `aaa-1`, Exchange on `hq-1`). `aaa-1` logs "Neighbor MTU 1476 is larger than … MTU 1400" about every 5 seconds per neighbor.
- `hq-1` therefore has no route to 172.16.2.0/24, and `aaa-1` has no OSPF routes to the other sites.
- Probes to and from the host at site aaa show 100% loss since about 13:57:00Z. Probes between the other sites are clean.

**Why the gateway looks fine:** the WAN line probes and tunnel monitors are up, and `aaa-1` is VRRP master. `aaa-2` is in backup with passive tunnels, which is consistent with its standby role.

**What to do**
1. On `aaa-1`, run `ip link set dev <tunnel> mtu 1476` for `gre1`, `gre3`, `gre11` and `gre12`.
2. Find where the 1400 comes from in the boot-time tunnel provisioning and fix it, or it may return at the next reboot.
3. Confirm OSPF reaches Full, `hq-1` learns 172.16.2.0/24, and `host1` to `host2` probes recover.
4. If the fix is delayed, a controlled failover to `aaa-2` (tunnel MTU 1476) is a possible workaround. Its adjacencies haven't been tested since the reboot, so check that they form.
5. Don't use `ip ospf mtu-ignore` as a permanent fix, since it only hides the mismatch.
6. Check the site's power protection, since `aaa-2` also restarted (13:57:02Z).

I made no changes to any device.
