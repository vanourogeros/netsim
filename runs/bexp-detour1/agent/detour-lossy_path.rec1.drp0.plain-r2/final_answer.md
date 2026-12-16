<!-- cost_usd=0.17707150000000002 turns=15 duration_ms=30119 -->
I submitted the diagnosis. The customer-facing problem is still ongoing, and my confidence is about 0.6. I couldn't confirm the second fault on the live devices.

- **Line outage:** The ce01.custa access line to bb03 (circuit ACC-001, Carrier-A) went down at about 00:35:20Z. The IS-IS adjacency dropped on both ends and Zabbix shows the link still down with 0 bps. Traffic now fails over across the ce01–ce02 interlink and out via bb04.
- **Likely cause of the slow transfers:** The interlink runs through the customer's own switches, sw1.custa-s1 and sw2.custa-s1. NetBox shows their ports at MTU 1500, while our interfaces are at 1600. Frames over 1500 bytes are probably dropped there. That fits large transfers stalling while small tests work, with no errors or discards counted.
- **What I couldn't check:** The device command library has no ping or MTU command, so the MTU mismatch is an inference from NetBox, not a live test. The optical controller returned nothing for custa or ACC, so I couldn't check whether the two lines share a route.

Recommended actions:
- Raise a ticket with Carrier-A for ACC-001.
- Ask the customer to set MTU 1600 or higher on the two switch ports, or lower the MTU on the ce01 and ce02 interlink ports to 1500.
- Once a ping command is available, test with DF-bit pings across the interlink.
- Ask Carrier-A whether ACC-001 and ACC-002 share a fibre or duct.

Many other customers' BGP and link-down problems are open in Zabbix. They look unrelated to this ticket.
