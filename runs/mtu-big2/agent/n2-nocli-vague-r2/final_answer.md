<!-- cost_usd=1.6828112 turns=73 duration_ms=159671 -->
## Diagnosis: large packets to site aaa are being dropped at aaa-1 (still ongoing)

**What's wrong:** there is a path MTU black hole inbound on **aaa-1 eth2** (LINE-0031, 198.18.3.2). Full-size tunnel packets from remote sites are discarded on arrival. Small packets get through, so ping, OSPF and the tunnel monitor all look healthy. That fits "some applications hang for some users, others are fine".

**Since:** about 14:38:30–14:38:57Z. It was still dropping packets in the latest samples, up to 14:40:27.

**Key evidence:**
- bax-1 sent about 3–4 Mbps towards aaa-1 over tunnel t183, and aaa-1's side of the tunnel received almost none of it.
- In the matching intervals, aaa-1 eth2 `rx_dropped` rose to 1779 and 1246, which lines up with what bax-1 sent.
- Traffic leaving site aaa shrank from 1476-byte to 1376-byte packets between 14:38:28 and 14:39:03. This suggests the underlay MTU is about 1400 instead of 1500.
- Inventory still shows eth2 at 1500 and the tunnels at 1476.

**Not confirmed:** I couldn't read the running MTU. The 1400 figure is inferred, and I can't tell whether aaa-1 or the ISP handoff changed it, or who made the change.

**What to do:**
1. Run `ip link show eth2` on aaa-1 and check the GRE interfaces too.
2. If eth2 is below 1500, restore it. If it is already 1500, test with don't-fragment pings and raise a fault with the ISP for LINE-0031.
3. If a fix will take a while, consider failing site aaa over to aaa-2, after checking that its line passes 1500-byte packets. I didn't test that.
4. Confirm that the drops stop and a large transfer into 172.16.2.0/24 completes, then check with the customer.

**Separate issues to ticket:**
- aac-1's second line (eth3, LINE-0072) is down, so that site has lost its redundancy.
- bag-2 loses all its tunnels for about 15 s at a time, repeatedly, and baj-2's alerts look similar.
- A number of hub-to-site tunnels have been fully down since about 14:38:02. Those I checked involve a standby gateway, and I didn't find the cause.
- Many gateways restarted routing and HA services around 14:37:30–45; confirm that was planned.
- "Connection table full" (`nf_conntrack`) messages appear on many devices and deserve their own check.

I submitted the diagnosis with confidence 0.88.
