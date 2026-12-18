<!-- cost_usd=0.2690942 turns=23 duration_ms=50673 -->
I've submitted the diagnosis, but my confidence in it is only moderate (about 0.5). I could prove the line outage but not why failover is slow.

- **Outage:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32Z on 2026-12-16. It was still down at the last sample, around 00:37Z. IS-IS to bb03 came up briefly at 00:34 and dropped again at 00:35. BGP from ce01 to bb01 and bb02 re-established at about 00:33.
- **Failover:** ce01's traffic now goes over the interlink to ce02 and out the ACC-002 line to bb04. ce01's eth2 interlink port is dropping outbound packets (about 3–350 per second). That fits the customer's report that large transfers stall while small tests mostly work.
- **Interlink path:** In NetBox the interlink is cabled through two customer switches (sw1 and sw2.custa-s1) with 1G ports. I suspect an MTU, speed or queue problem there, but I couldn't confirm it.
- **Shared route:** All three access lines are from Carrier-A, so the "different routes" assumption is unproven. I found no optical services for these lines in Ciena, so I couldn't check for a shared fibre.
- **Unrelated:** Many stale BGP and link-down alarms from other customers are open on bb01, bb02 and bb04. They have nothing to do with this ticket.

Recommended next steps:
1. Open a ticket with Carrier-A for ACC-001 and ask whether it shares a route with ACC-002.
2. Check the optics on both ends of ACC-001.
3. Inspect the ce01–sw1–sw2–ce02 interlink for MTU and queue drops.
4. Run large DF pings across the interlink, and check the load and any policing on the ce02 to bb04 line.
