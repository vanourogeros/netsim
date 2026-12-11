<!-- cost_usd=0.3162157 turns=31 duration_ms=49625 -->
I submitted the diagnosis, but it only partly answers the ticket. The carrier outage is confirmed. I did not find the cause of the partial traffic loss.

- **Confirmed:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at 11:17:51Z. It was still down when I picked up the ticket. bb03 logged "Network is down" on eth3, and the IS-IS adjacency dropped on both ends.
- **MTU theory:** I could not support it on the routers. ce01, ce02, bb04 and bb06 are all at 1600 on the access and interlink ports, and the bb04 core links are at 9100. The only 1500 hops are the customer switches (sw1/sw2.custa-s1) that sit on the ce01-to-ce02 interlink. I could not check those live because they aren't in the command library.
- **"Different routes":** All three custa access lines are Carrier-A. The optical inventory shows the bb04 core links riding the same 6500 shelves, so a shared path is plausible. That is not proven either.
- **Not checked:** I did not look at IS-IS or BGP route state on ce01 and ce02, or trace the failover path hop by hop.

I put confidence at 0.3. The next steps are to open a fault with Carrier-A for ACC-001 and ask for the physical route. Then run DF-bit pings of increasing size from ce01 across ce02 and bb04 to find the hop that drops large packets, and check the customer switch MTUs.
