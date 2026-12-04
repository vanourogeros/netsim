<!-- cost_usd=0.7833334000000001 turns=56 duration_ms=81174 -->
## aaa-1 can't complete OSPF with its neighbours after the power outage

**Status: still ongoing at 10:53:07Z.** aaa-1 had only been back about 55 s at that point, so re-check. After its earlier start at 10:50:45, adjacencies reached Full within seconds.

### What's wrong
- aaa-1 restarted its routing daemons at 10:52:07 and became VRRP master at 10:52:12.
- All 26 of its OSPF neighbours are stuck in **ExStart**, and it has no OSPF routes in its forwarding table (219 before the outage).
- hq-1 shows aaa-1 in **Exchange/Loading**, while aab-1 and baa-1 show it in **ExStart**. hq-1 also lost 22 OSPF routes.
- The tunnel monitor shows aaa-1's tunnels up, and its ISP line is active. This is why the gateway looks fine on a quick check.
- aaa-2 is backup and forms no OSPF adjacencies in that role, so it offers no alternative path.

### Likely cause
I think aaa-1's **tunnel MTU is now lower than its peers'**, possibly because a setting wasn't saved across the reboot. The neighbour states fit that pattern, but I couldn't observe MTU directly, so treat it as unconfirmed (confidence about 0.72). A local filter or another fault that makes aaa-1 discard incoming database description (DBD) packets isn't ruled out.

### Next steps
1. On aaa-1, hq-1 and hq-2, compare tunnel MTUs using `ip link show` and `show ip ospf interface`.
2. Confirm with `debug ospf packet dd` or a capture on `gre1`. If the MTUs match, check firewall rules, router IDs and the running FRR config.
3. Restore the correct MTU and make it persist across reboots. Use `ip ospf mtu-ignore` only as a temporary workaround.
4. If a fix will take a while, consider failing over to aaa-2, after checking its MTU first.
5. Verify that neighbours reach Full and that 172.16.1.0/24 can reach 172.16.2.10.

### Other observations (not shown to be related)
- NTP offset messages and `/var/log` at 81–89% on aaa-1, aaa-2 and hq-1.
- "Connection tracking table full" drops on aaa-2 and hq-1.
- The aaa-2 tunnel to bak-2 (t140) is flagged slow.

I submitted this diagnosis; I made no changes to any device.
