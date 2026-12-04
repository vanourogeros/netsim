<!-- cost_usd=0.8320061000000001 turns=53 duration_ms=78936 -->
## aab (172.16.3.0/24): problem still ongoing as of 10:59:38Z

aab-1 being master again does **not** mean the site has recovered.

| # | Finding | Evidence | State |
|---|---|---|---|
| 1 | **What raised the ticket:** aab-1 restarted uncleanly three times, and aab-2 took over each time | Uptime reset at about 10:57:22, 10:58:02 and 10:58:42; aab-2 became master at 10:57:11, 10:57:51 and 10:58:31 | No repeat since the last boot, but that's under a minute; cause unknown |
| 2 | **Current outage:** aab-1 installs no OSPF routes because of `ip protocol ospf route-map RM-OSPF-IN`, a bare `deny 10` | OSPF routes in the forwarding table went from 219 to 0 between 10:59:02 and 10:59:07; LAN-side transmit on aab-1 halved | **Active** |
| 3 | **No usable standby:** ospfd on aab-2 is down | Died at 10:58:13; restarts failed at 10:58:18 and 10:59:23; during the 10:58:31 takeover it couldn't route between sites | **Active** |

- **Misleading health signal:** aab-1 still shows 26 OSPF neighbors in Full state, so neighbor monitoring looks fine.
- **Traffic impact:** I infer that traffic from remote sites still reaches the LAN, but replies and outbound traffic follow the default route to the ISP and are lost.

### Actions, in order
1. **Remove the route-map from aab-1**, in both the running config and the central intended config, which also contains it. Check that about 219 OSPF routes return and that host3 can reach remote sites both ways. Find out who added it.
2. **Don't fail over to aab-2 or reboot aab-1 as a workaround** until aab-2's ospfd is fixed.
3. **Repair ospfd on aab-2** and confirm it forms neighbors and installs routes as master. Also check its `nf_conntrack table full` drops.
4. **Investigate aab-1's restarts** through console or hypervisor logs, power and crash dumps, and keep watching its uptime. I found no log explaining them.

Other noise on the pair (DHCP "no free leases", `/var/log` above 80%, NTP offset, tunnel and probe warnings) isn't shown to cause this ticket, but deserves separate follow-up.

I submitted the diagnosis with confidence 0.88. I made no changes to any device.
