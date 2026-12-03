<!-- cost_usd=0.2719665 turns=25 duration_ms=32171 -->
**Diagnosis: the problem is still ongoing.** `aaa-1` came back from the power outage with the wrong tunnel MTU, so OSPF can't re-form its adjacencies.

**Evidence (as of 13:57:51 UTC on 30 Nov)**
- `aaa-1` stopped answering around 13:56:30, restarted at 13:56:52 and became VRRP master again at 13:56:55.
- Its tunnels `gre1`, `gre3`, `gre11` and `gre12` now have **MTU 1400**. The tunnels on `hq-1` and `aaa-2` are at 1476.
- `aaa-1` logs `Neighbor … MTU 1476 is larger than … MTU 1400` every 5 s for `hq-1` and `aab-1`.
- OSPF is stuck in ExStart on `aaa-1` toward `hq-1` and `aab-1`. `hq-1` shows the same adjacency in Exchange.
- `aaa-1` has no routes to remote LANs, and `hq-1` has no route to `172.16.2.0/24`.
- `host1` → `host2` probes are at 100% loss. They were clean from 13:55:50 to 13:56:30.
- `aaa-2` is the standby with passive tunnels, so it provides no alternative path while `aaa-1` is master.

**Why the gateway looks fine:** the interfaces are up, and the ISP line probes and tunnel monitors report healthy. The fault shows in the OSPF neighbour state and the tunnel MTU.

**What to do**
1. Set MTU 1476 on the four tunnels on `aaa-1`, for example `ip link set dev gre1 mtu 1476`, and the same for `gre3`, `gre11` and `gre12`.
2. Check that OSPF reaches Full, `172.16.2.0/24` reappears on `hq-1`, and pings between `172.16.1.0/24` and the aaa site succeed.
3. Find where the 1400 value comes from in the boot or provisioning scripts, or it may return at the next reboot. The central FRR config sets no tunnel MTU, and I didn't confirm the source.
4. Add alerts for mismatched tunnel MTUs and for OSPF neighbours that aren't Full.

I couldn't change anything with these read-only tools, so the fix still needs to be applied. I submitted the diagnosis with confidence 0.95.
