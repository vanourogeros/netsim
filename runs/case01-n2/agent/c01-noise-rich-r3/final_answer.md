<!-- cost_usd=0.3409957 turns=35 duration_ms=42381 -->
## Site aaa is still unreachable from HQ: tunnel MTU mismatch on aaa-1

**Status: ongoing.** Probes from host1 (HQ) to host2 (aaa) have shown 100% loss from 14:32:20Z through 14:33:34Z, when I picked up the ticket.

### Root cause
After restarting at about 14:32:34Z, aaa-1 brought up `gre1`, `gre3`, `gre11` and `gre12` with **MTU 1400**. The peer I checked live, hq-1, uses **1476**, and aaa-1's logs show aab-1 advertising 1476 too.

- **OSPF is stuck:** aaa-1 sits in ExStart with hq-1 and aab-1, and logs `Neighbor MTU 1476 is larger than ... MTU 1400`. hq-1 sits in Exchange and keeps resending its database description.
- **Routes are missing:** aaa-1 learns no remote routes, and hq-1 has no route to 172.16.2.0/24.
- **Why the gateway looks fine:** aaa-1 is VRRP master, its ISP line probes are up, and the tunnels to hq-1 and aab-1 report up. Only the routing adjacency fails.
- **Link to the power outage:** these adjacencies reached Full at 14:31:22Z, before the restart. The 1400 value probably comes from a boot or persisted setting that took effect on reboot, but I couldn't verify where it is set.

### What to do
1. On aaa-1, set the MTU back to 1476 on all four tunnels, for example `ip link set dev gre1 mtu 1476`, and repeat for `gre3`, `gre11` and `gre12`.
2. Fix whatever applies 1400 at boot or through provisioning, or the fault will return on the next reboot.
3. Confirm OSPF reaches Full, hq-1 learns 172.16.2.0/24, and the host1 to host2 probes recover.
4. Use `ip ospf mtu-ignore` only as a temporary workaround.

aaa-2 is the backup gateway and has no OSPF neighbours, so it isn't providing another path. Its tunnels are at 1476; check they stay that way.

### Separate issues to follow up
These don't explain the aaa outage:
- **hq-2 (standby), LINE-0021:** line probes failed intermittently around 14:32:10–14:32:20 and again from 14:33:20, and its tunnels are currently reported down. HQ redundancy is degraded, so open a ticket with the ISP.
- **aab-2, LINE-0061:** there are occasional probe failures and some tunnel loss. Keep an eye on it.

I submitted the diagnosis with confidence 0.95. I made no changes to any device.
