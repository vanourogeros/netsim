<!-- cost_usd=0.2861237 turns=21 duration_ms=39674 -->
I've submitted the diagnosis. My confidence is about 0.55 because I couldn't confirm the MTU mismatch on the devices.

**What's wrong:**
- **Carrier line down:** The line from ce01.custa eth1 to bb03 eth3 (circuit ACC-001, Carrier-A) is still down. The IS-IS adjacency flapped at 00:32Z and again at 00:35Z, and Zabbix shows the link down on both ends since about 00:35Z. Core links and the other access links show 0 errors and 0 discards.
- **Incomplete failover:** Failover from ce01 goes over its interlink to ce02, then bb04. NetBox shows that interlink now runs through the customer switches sw1 and sw2. Those switches are set to 1500-byte MTU, while the ce eth2 ports are set to 1600. Full-size packets would be dropped there. That would explain why bulk transfers stall and small tests like ping still work.
- **Timing doubt:** The NetBox changes are timestamped around 00:41Z, which is later than the ticket's 00:37Z "now". I couldn't reconcile that.

**What I couldn't check:**
- The optical controller returned nothing for the custa services, so I couldn't tell whether the two carrier lines share a physical route.
- I couldn't run MTU or ping tests on the devices.

**Recommended next steps:**
- Escalate ACC-001 to Carrier-A, and ask for the physical routes of ACC-001 and ACC-002.
- Align the MTU on the ce01–ce02 interlink path, either by raising sw1 and sw2 to 1600 or lowering the ce eth2 ports to 1500. Then confirm with a don't-fragment ping of 1500 bytes or more.
- Ask the customer who recabled the interlink through sw1 and sw2, and retest a large transfer afterwards.

The older unresolved BGP-down and link-down alarms for other CEs are unrelated to this ticket. I listed them as other findings.
