<!-- cost_usd=0.9954642 turns=60 duration_ms=110389 -->
## Handover: "Network interruptions today"

**The problem is still ongoing, despite the customer saying it seems fine.** The ticket names no site, so I matched it to the sites with user-visible loss in the probes. My confidence is moderate (about 0.5), so please confirm the site and times with the customer.

### Act now: site `aab`
- **No traffic getting through:** at 00:32:52, `aab-1` is VRRP master and has OSPF neighbours up, but none of its 123 OSPF routes are in the forwarding table. `host1` to `host3` has had 100% loss since 00:32:20.
- **Likely cause:** `route-map RM-OSPF-IN deny 10`, applied with `ip protocol ospf route-map`, is in both the running and central config. Fix both. I found no log of when it was added; the timing comes from when the routes dropped out.
- **Earlier short drops:** `aab-1` restarted at 00:30:37, 00:31:17 and 00:31:57, failing over to `aab-2` and back each time. Telemetry doesn't show why.
- **Weak backup:** `ospfd` on `aab-2` died at 00:31:27 and has failed to restart. Check this before moving mastership to it.

### Resolved: site `aac`
`aac-1` lost all OSPF routes from its forwarding table from about 00:23:17 to 00:26:17, cutting the site off for about 3 minutes. It looks like the `aab-1` symptom, but its running config has no filter now, so the trigger is unconfirmed.

### Other open faults

| Device | Issue | Impact |
|---|---|---|
| `hq-2` | ISP line `LINE-0021` drops for 10–20 s about every minute | No clear probe impact (`hq-1` is master), but HQ redundancy is degraded |
| `baj-1` | Tunnel to `bal-1` has MTU 1400 against 1476; OSPF stuck since about 00:25:53 | That direct link has no OSPF adjacency |

### Minor
- `bae-2`'s ISP line has intermittent brief probe losses.
- `aaa-2` restarted once at 00:14.
- `ospfd` on `bab-2` crashed at 00:14 and recovered.
- The tunnels from `hq-1` to `bab-2` and `bah-2` have been down since 00:05; I didn't establish why.

### Next steps
1. Remove the route filter on `aab-1` and check that probes to `host3` recover.
2. Find out why `aab-1` is restarting, and repair `ospfd` on `aab-2`.
3. Check change and automation history for both `aab-1` and `aac-1`.
4. Raise an ISP fault for `LINE-0021` and correct the MTU on `baj-1`.
5. Don't tell the customer it's fixed until `aab` has stayed stable.

I've submitted the diagnosis as **ongoing**. I made no changes to any device.
