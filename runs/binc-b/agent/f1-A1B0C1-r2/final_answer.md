<!-- cost_usd=0.4444225 turns=45 duration_ms=67043 -->
The diagnosis is submitted. My main finding is below, and the problem is still ongoing.

- **Link down:** The ce01.custa to bb03 access line (ACC-001, Carrier-A) went down at 11:17:51Z. The IS-IS adjacency dropped and Zabbix link-down alarms fired on both ends. It hasn't recovered.
- **Failover path:** ce01 now reaches ce03 through its eth2 into the customer switches sw1.custa-s1 and sw2.custa-s1, then ce02, bb04, the core and bb06. I confirmed this from the routes on ce01 and ce03.
- **MTU mismatch:** The ce routers and core links are at 1600 or higher. NetBox shows both customer switches at MTU 1500. Small packets pass, and anything over 1500 bytes is silently dropped, which matches the engineer's test.
- **Not confirmed:**
  - I read the switch MTU from NetBox only. The switches are customer devices, so I couldn't query them live.
  - I didn't find any evidence that the two lines share a physical route.
  - The Ciena inventory had no services mapped to the access lines.

I rated confidence at 0.7.

**Recommended next steps:**
1. Raise the MTU on both customer switches to at least 1600, or lower the MTU on the ce01 and ce02 interlink ports to 1500.
2. Finish the DF-bit ping test to confirm the 1500 limit.
3. Open a Carrier-A ticket for ACC-001 and ask for the physical routes of both lines.
