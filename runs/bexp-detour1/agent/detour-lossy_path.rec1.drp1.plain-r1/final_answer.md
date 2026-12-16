<!-- cost_usd=0.18646189999999999 turns=13 duration_ms=28971 -->
**Diagnosis submitted.** The problem is still ongoing. I put confidence at 0.7, because the switch MTU comes from NetBox only and I did not confirm it live.

Two things are wrong:

1. **ce01's access line is down or flapping.** Circuit ACC-001 (Carrier-A, ce01 eth1 to bb03 eth3) dropped at about 00:32:15 UTC. IS-IS and BGP on ce01 fell with it. The line came back at 00:34:20 and dropped again at 00:35:20. Zabbix shows both ends down with 0 bps.

2. **Failover is broken for large packets.** ce01's traffic now goes through the customer's own switches (sw1 and sw2) to ce02 and out via bb04. NetBox shows ce01 and ce02 at MTU 1600 on those ports, but the switches at 1500. ce01 eth2 shows about 28 to 49 outbound discards per second. That fits small tests working while bulk transfers stall.

I can't see the switches, since they are customer-owned and unmonitored. ce01 and ce02 are both Carrier-A lines, so they may share a route despite what the customer believed. Ciena had no record of the service, so I found no optical cause for the drop.

**Recommended actions:**
- Open a fault with Carrier-A on ACC-001, and ask whether it shares a route with ACC-002.
- Ask the customer to raise the switch MTU to at least 1600. Alternatively, lower the MTU on the ce01/ce02 interlink ports or clamp TCP MSS in the meantime.
- Check the MTU on the interlink live with don't-fragment pings.
- Once the line is stable, confirm the IS-IS and BGP sessions on ce01 are up and have the customer retest large transfers.

Many other CE link-down and BGP-down problems are open in Zabbix. They look unrelated to this ticket.
