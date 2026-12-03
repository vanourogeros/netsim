<!-- cost_usd=0.4075131 turns=32 duration_ms=40700 -->
## Ticket result: site aaa is still unreachable (ongoing)

**Cause:** after the power outage, `aaa-1` (VRRP master) came back with **MTU 1400 on gre1, gre3, gre11 and gre12**. Its peers use 1476, so OSPF can't finish exchanging routes.

**Evidence**
- **Stuck adjacencies:** `aaa-1` shows `hq-1` and `aab-1` stuck in ExStart, and `hq-1` shows `aaa-1` stuck in Exchange. The log repeats `MTU 1476 is larger than ... MTU 1400`.
- **Missing route:** `hq-1` has no route to 172.16.2.0/24.
- **Probes:** loss to host2 is 100% from every other site since the 14:23:30 UTC bucket.
- **Timing:** after the first start at about 14:22, adjacencies reached Full and probes briefly passed with no loss. The site restarted again at about 14:23:27, and the MTU errors appear after that restart.
- **Why the gateway looks fine:** the interfaces are up/up, VRRP is master and the tunnel monitor mostly reports the tunnels up.

`aaa-2` is the VRRP backup and still has MTU 1476. Its passive tunnels with no OSPF neighbours appear to be normal backup behaviour.

**Actions** (I made no changes; my access is read-only)
1. Set MTU 1476 on the four GRE tunnels on `aaa-1`, for example `ip link set dev gre1 mtu 1476`.
2. Find where the 1400 comes from in the boot or tunnel provisioning and fix it there, or it may return at the next reboot. I haven't identified the source.
3. Confirm OSPF reaches Full, `hq-1` learns 172.16.2.0/24, and host1 can reach host2 again.
4. Don't use `ip ospf mtu-ignore` as a workaround, because it only hides the mismatch.

**Check separately**
- The tunnel monitor showed `gre3` (to `hq-2`) briefly down at about 14:24:06–14:24:11, then up again. I didn't determine why.
- The site's DHCP server is logging `no free leases`.
- The site's power supply needs follow-up.

I submitted the diagnosis with confidence 0.95.
