<!-- cost_usd=0.5905602999999999 turns=40 duration_ms=64093 -->
## Site aaa still unreachable from HQ: OSPF not re-forming on aaa-1

**Status:** the problem was still present at 08:28:11 UTC. I've submitted the diagnosis with confidence 0.75.

### What's wrong
aaa-1 came back from the power outage and is VRRP master, but its OSPF adjacencies never reached Full. It has **no OSPF routes in its forwarding table**, so it has no route to 172.16.1.0/24.

| Adjacency (08:27:17–08:28:07) | State |
|---|---|
| aaa-1 → hq-1 and aab-1 | ExStart |
| hq-1 → aaa-1 | Exchange |
| aab-1 → aaa-1 | ExStart |

The tunnels, IKE, ISP line and routing daemons all show healthy, which is probably why the gateway looks fine. Hellos also pass both ways.

### Likely cause
**aaa-1's GRE tunnel MTU is probably now lower than its peers'**, so it rejects their database description packets. The state pattern above fits this, but it is an inference: I had no CLI access to read the running MTU, and no log mentions MTU. Also, only about 55 seconds of data exist since the reboot, although adjacencies formed within seconds before the outage.

### What to do
1. **Compare MTUs:** run `ip link show` and `show ip ospf interface` on aaa-1 (gre1, gre3, gre11, gre12) and on the matching peer interfaces.
2. **Fix and persist:** if they differ, correct aaa-1 and save it in the boot or provisioning config. Don't rely on `ip ospf mtu-ignore`.
3. **If they match:** capture the database description packets on gre1 at both ends, and compare aaa-1's running config with the intended one.
4. **Check aaa-2:** its tunnels need the same MTU check, since it also restarted and a failover could hit the same fault.
5. **Verify:** confirm Full adjacencies and OSPF routes, then test from 172.16.1.0/24 with both small and large packets.

### Also noticed (not the cause)
- The intended config marks the tunnel interfaces `ospf passive`, yet adjacencies form, so the running config must differ.
- aaa-1 and aaa-2 have older warnings that predate the outage, including `/var/log` at 82–88% full, an occasionally full connection-tracking table and NTP offset. They're worth a separate cleanup.
