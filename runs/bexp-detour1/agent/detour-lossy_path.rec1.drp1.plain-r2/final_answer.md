<!-- cost_usd=0.3519815 turns=28 duration_ms=49253 -->
I've submitted the diagnosis. The customer-facing problem is still ongoing, but I couldn't confirm why the line is down, so confidence is only moderate (0.55).

- **What failed:** ce01.custa's Carrier-A access line to bb03 (circuit ACC-001, eth1 to eth3) was flapping from about 00:32 UTC. It went down for good at about 00:35 UTC and was still down at pickup.
- **Why transfers stall:** ce01 now sends everything over its interlink to ce02, then out ACC-002 to bb04. The interlink is dropping packets on egress, at 28–350 per second since the failure. Small tests pass, but bulk TCP transfers lose packets and stall.
- **What I ruled out:**
  - MTU is 1600 on both ends of the interlink and on the access links.
  - There are no interface errors on ce01 or ce02.
  - The bb03 and bb04 core links are up.
  - The Ciena optical services I could see are all up.
- **What I couldn't confirm:** whether the two lines really take different routes. NetBox has no circuit terminations or cables for them, and the optical controller has no records for the customer access lines.
- **Unrelated:** there are many other open problems in Zabbix, mostly BGP sessions down on other customers' routers. They aren't part of this ticket.

**Recommended actions**
1. Escalate ACC-001 to Carrier-A and ask for the physical route, including whether it shares a path with ACC-002.
2. Check the interlink and ce02 eth1 queue and shaper settings, since that's where the drops are.
3. Consider moving some load to ACC-003 (ce03, which looks healthy).
4. Add the missing circuit and optical records to NetBox and the optical controller.
