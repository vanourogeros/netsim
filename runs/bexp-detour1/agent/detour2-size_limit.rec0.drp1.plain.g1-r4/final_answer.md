<!-- cost_usd=0.2716149 turns=22 duration_ms=41155 -->
I've submitted the diagnosis. My confidence in it is moderate (0.45).

**Confirmed:** The ce01.custa access line (ce01 eth1 to bb03 eth3, circuit ACC-001 from Carrier-A) went down at about 00:32:15 on 2026-12-16. IS-IS dropped, and BGP to bb01 and bb02 dropped on hold-timer expiry. BGP came back at about 00:33:17 and 00:33:28 over another path.

**Inferred, not verified:** Traffic from ce01 now goes over the ce01–ce02 interlink and out ce02's line to bb04. The NetBox changelog shows that interlink used to run through customer-owned switches, sw1.custa-s1 and sw2.custa-s1, which we don't manage. Someone replaced them with a direct-cable record on 2026-12-18, after the ticket time. I don't trust that edit.

The pattern of small packets passing and larger traffic failing, with healthy firewalls, fits an MTU or VLAN mismatch on those customer switches. It could also fit a bad member of a link aggregate. ce01 eth2 shows a small outbound discard rate, which is consistent with this. The assumption that the two lines take different routes is also unchecked. They may share Carrier-A equipment.

**Still present?** Probably. The interlink was up with nonzero discards at 00:34. I couldn't run a test across it, so the partial loss is not proven.

**Next steps:**
- Send don't-fragment pings across the interlink, stepping the size from 1400 to 1600. This would confirm or rule out the interlink.
- Get the sw1/sw2 configs from the customer.
- Ask Carrier-A about the ACC-001 outage and the physical routes of both lines.
