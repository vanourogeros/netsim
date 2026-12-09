<!-- cost_usd=0.5068933999999999 turns=42 duration_ms=71623 -->
I've submitted the diagnosis. The cause is a carrier access line failure, and I only partly explained the "much traffic does not pass" complaint (confidence about 0.55).

- **Cause:** ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 18:55:37Z. Both ends logged it at the same moment, and nothing on either router explains it. It looks like a carrier or physical-path problem.
- **Why failover looked incomplete:** ce01's iBGP sessions to bb01 and bb02 hit hold-timer expiry at 18:55:45-46 and only came back at 18:56:52-54. Until then ce01 could not use routes to the other site, so some traffic passed and much did not.
- **Current state:** The line is still down, but routing has reconverged. IS-IS, LDP and BGP are up on ce01, and test flows now cross the ce01 to ce02 interlink and then bb04, bb05, bb06 to ce03. I found no hard loss on that path, only small tx drops and queue backlog on the interlink around 18:57:05-35.
- **Not confirmed:** I couldn't test large packets or MTU on the interlink (config and NetBox say 1600, but the interlink has `no isis hello padding`). I also couldn't confirm the customer's claim that the two lines take different routes. Both CPEs hang off bb03 and bb04, so custa now depends on ACC-002 and the bb04 core.
- **No alert:** Monitoring raised no alert for this outage.

Next steps:
- Escalate ACC-001 to Carrier-A and ask for a fibre-route check against ACC-002.
- Run a large-packet ping test across the interlink.
- Ask the customer to confirm traffic works now.
