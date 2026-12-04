<!-- cost_usd=0.9822169999999999 turns=41 duration_ms=80615 -->
## The site aaa transfer hangs are most likely an MTU black hole on `aaa-1` eth2 (LINE-0031), and it is still happening

`aaa-1` is the active gateway for aaa. Its WAN interface is silently dropping large inbound packets. Its running MTU appears to be about 1400, while inventory says 1500. The problem started between about 14:38:28 and 14:38:57 UTC, and drops were still occurring in the latest polls at 14:40:27.

### Evidence
- **Drops match a lost transfer:** `bax-1` sent a large-packet UDP stream to an aaa host at about 14:39:42–49. In the same window, `aaa-1` eth2 dropped 3025 inbound packets, which matches the volume sent. None of that stream showed up on the `aaa-1` tunnel from `bax-1`.
- **Downloads stall:** TCP transfers towards aaa show a full-size segment leaving the sender and no bulk flow after it. `aaa-1` eth2 shows small, recurring drop bursts consistent with retransmissions.
- **Uploads adapted:** packets sent from aaa shrank from 1476 to 1376 bytes. Adding the 24-byte GRE header gives 1400, which explains why uploads still work.
- **Small traffic passes:** this is why ping and the line probes look healthy.

### Not confirmed
I couldn't run commands on the router, and I found no MTU metric or change log. The 1400 value is inferred, and I don't know what changed it. A length-based ingress filter on eth2 could also cause the drops, though it explains the smaller upload packets less well. I put confidence at 0.9.

### Next steps
1. On `aaa-1`, run `ip -d link show eth2` and `tc filter show dev eth2 ingress`, and check the firewall for length-based rules.
2. If the MTU is low, restore it to 1500, make it persistent, and check what changed around 14:38. Then flush cached path MTU on `aaa-1` and affected hosts.
3. Verify from HQ with `ping -M do -s 1448 172.16.2.10` and a real download, and confirm the eth2 drop counter stops rising.
4. If the fix will be delayed, consider failing over to `aaa-2`. First test that large inbound packets get through there, since it has also logged eth2 brownouts.
5. If eth2 is already at 1500 with no filter, capture on eth2 and escalate to the ISP.

### Check separately
I didn't find a link between these and this ticket:
- Many tunnels are alerting as down, including all those from aaa, aab and HQ to `bag-2` and `baj-2`.
- `eue-1` has an open ISP outage on eth2.
- The aaa gateways are logging full connection-tracking tables, exhausted DHCP leases and disk usage warnings.

I've submitted the diagnosis.
