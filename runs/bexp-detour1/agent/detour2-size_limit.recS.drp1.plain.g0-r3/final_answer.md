<!-- cost_usd=0.5338709000000001 turns=36 duration_ms=84617 -->
I've submitted the diagnosis, but only the carrier-line fault is confirmed. The failover problem is a likely cause that I didn't verify. My confidence is about 0.4.

- **Confirmed:** the Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32Z and was still down at ticket time. The IS-IS adjacency dropped and the BGP sessions from ce01 reset. I found no fault in the optical layer, where all ports and services report up.
- **Failover:** routing did reconverge. ce01 now reaches ce03 only through the interlink to ce02, and ce02 then goes out its own line to bb04.
- **Likely cause of the partial failure:** NetBox shows the ce01–ce02 interlink running through two customer switches, sw1 and sw2. These are 1GE ports with no documented MTU, while the CE ports are set to 1600 for MPLS labels. If the switches are at 1500, large labelled packets would be dropped silently and small ones would still pass. That would match "some traffic passes, much does not". ce01's interlink port started showing outbound discards at the moment failover began, after zero before.
- **Not verified:**
  - I couldn't check the switch MTU or the actual drop point.
  - I couldn't confirm whether the two carrier lines really take different routes. The optical controller has no services tagged with the circuit IDs.
- **Odd data:**
  - NetBox changelog entries for the interlink cabling are dated 2026-12-18, after the ticket time, so that timeline needs checking.
  - Many unrelated BGP and link-down problems on other customers' routers are open in Zabbix and predate this incident.

**Recommended actions:**
- Open a ticket with Carrier-A for ACC-001. Ask whether its route is shared with the other two lines.
- Check the MTU on sw1 and sw2 with a DF-bit ping of about 1500–1600 bytes between ce01 and ce02.
- Raise the switch and inter-switch ports to at least 1600, or match the CE MTU to the switches, or patch ce01 and ce02 directly.
- Correct NetBox to show the real switched interlink path.
