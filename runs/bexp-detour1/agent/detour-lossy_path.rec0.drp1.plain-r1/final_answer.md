<!-- cost_usd=0.46112480000000006 turns=35 duration_ms=66670 -->
I've submitted the diagnosis, but I only found part of the cause, so my confidence is low (0.35).

- **Line outage:** the ce01.custa to bb03 access line (Carrier-A circuit ACC-001, ce01 eth1 and bb03 eth3) went down at about 00:35:20 UTC. It had flapped at 00:34:20. It was still down when I last checked at 00:37.
- **Partial failover:** ce01 still has BGP to bb01 and bb02. Its traffic now crosses the interlink to ce02 and leaves through bb04.
- **Impairment:** ce01's interlink port (eth2) started dropping outbound packets at the same time as the failure, at roughly 0.2 to 6 per second. Customer-facing traffic on ce01 eth3 was about 1 to 20 Mbps before the failure and mostly under 100 kbps afterwards. That fits the slow, stalling bulk transfers while small tests still work. MTU is not the cause.
- **Different routes:** all three custa access lines are from Carrier-A. I found nothing in NetBox or the optical inventory showing that the two lines take different routes. The optical inventory doesn't cover the access lines, so a shared fibre is possible but unconfirmed.
- **What I didn't find:** why the interlink is dropping packets. The core links I checked (bb04 and bb06) showed no discards.

At 00:30:54 the FRR routing daemons restarted on many routers at once. That produced a lot of log noise, and I did not treat it as the cause. Several unrelated customer routers also have BGP-down problems that have been open for days.

Recommended next steps:
- Ask Carrier-A for the physical routes of ACC-001 and ACC-002.
- Check ce01 eth2, ce02 eth2 and bb04 eth4 for drops, queues and policers.
- Check the Ciena optical layer on the bb04 to bb06 and bb06 to bb01 paths.
- Confirm that return traffic from ce03 is symmetric after the failover.
- Find out why the daemons restarted at 00:30:54 and why ACC-001 flapped.
