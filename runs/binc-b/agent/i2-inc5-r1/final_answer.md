<!-- cost_usd=0.2662739 turns=11 duration_ms=31756 -->
bb05 rebooted unexpectedly at 11:31:26 UTC and recovered by itself. Nothing is still down; the open work is finding out why it rebooted.

**What happened**
- **11:31:26:** bb05 dropped off with no warning in its own logs. bb01 and bb02 logged "Peer closed the session". The IS-IS routing adjacencies from bb04, bb06 and ce04.custb went down at the same time. That set off the link-down, ping and BGP alarms on bb04, bb06, bb01, bb02 and ce04.custb.
- **11:32:01:** bb05's routing software started from scratch. Its uptime now reads 61 s, so the whole router rebooted, not just a routing process.
- **11:32:02:** IS-IS was back up on all three links.
- **11:32:37–45:** BGP to bb01 and bb02 was up again, and ce04.custb's BGP recovered at 11:32:38.

Customers that only connect through bb05 (custb's ce04, plus the customer routers on bb05's access ports) lost connectivity for about 70–80 seconds.

**Current state:** bb05 is fully healthy. All interfaces are up, with 3 IS-IS adjacencies, 3 LDP sessions and BGP Established to bb01 and bb02. Every bb05-related alarm has cleared.

**Still to do**
1. Check whether anyone rebooted bb05 on purpose. I found no NetBox change or other record of one.
2. If it wasn't planned, pull bb05's console, kernel, host/hypervisor and power logs and any crash files. The logs I can see don't show the cause.
3. Watch bb05 for further reboots.
4. Separately, the BGP process on ce04.custb crashed at 11:28:51. It took about 1.5 minutes to recover because the first two automatic restarts failed. This is a different issue and worth its own look.

The many long-standing CE BGP and link alarms elsewhere were open before this event and aren't related to it.
