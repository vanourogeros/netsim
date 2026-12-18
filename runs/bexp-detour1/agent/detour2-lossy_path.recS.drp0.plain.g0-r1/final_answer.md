<!-- cost_usd=0.4003986 turns=31 duration_ms=62103 -->
I've submitted the diagnosis, but I only found half of the problem. My confidence is low, about 0.4.

**What I found:** The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) is down and has been flapping. IS-IS on it dropped at 00:32:15, recovered at 00:34:20, and dropped again at 00:35:20. ce01's BGP sessions to bb01 and bb02 timed out at about 00:32:21 and 00:32:24, then re-established before the line went down again. The line is still down now. ce01 depends on its interlink to ce02 and on ACC-002 (ce02 to bb04). ACC-002 is up with no errors or discards, and ACC-003 (ce03 to bb06) is also up.

**What I didn't find:** I couldn't confirm why large transfers stall while small tests work. The Ciena controller had no services or ports labelled for the access lines, so I couldn't check whether ACC-001 and ACC-002 share a fibre or duct. MTU is 1600 on the interfaces I checked, so I found no MTU mismatch either.

**Other notes:**
- All the custa routers and bb03 restarted FRR at about 00:30:54, a few minutes before the flaps.
- NetBox has an 18 Dec change that relabels the ce01/ce02 interlink as running through customer switches (sw1/sw2.custa-s1). It is dated after the ticket time, so I can't tie it to this incident.

**Next steps for you:**
- Open a ticket with Carrier-A for ACC-001 and ask for the physical routes of ACC-001 and ACC-002.
- Check optics on both ends of ACC-001.
- Run large DF-bit pings from ce01 across the ce02 path to confirm or rule out an MTU problem.
- Check the load on ACC-002 and bb04's core links.
- Shut ce01 eth1 until the line is stable.
