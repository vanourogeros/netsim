<!-- cost_usd=0.355767 turns=40 duration_ms=57501 -->
I've submitted the diagnosis. Two problems are behind the ticket, and neither is fixed yet.

1. **Carrier line down.** The Carrier-A line ACC-001 (ce01 eth1 to bb03 eth3) dropped at about 11:17:51Z and is still down. About 80 seconds later, another customer's line on bb06 (ce047.org029) also dropped. I couldn't tell whether the two are related, because the optical controller showed no alarms and no custa services.

2. **Failover path MTU.** With ce01's line down, its traffic goes over the ce01–ce02 interlink and out through ce02. NetBox shows that interlink runs through the customer switches sw1.custa-s1 and sw2.custa-s1, both set to MTU 1500. The CE routers and carrier access ports are 1600, so packets larger than 1500 bytes are dropped. That fits the symptom of small packets passing and large ones lost. I didn't check the switches' live MTU, so the 1500 figure comes from NetBox only. The live ce01 and ce02 eth2 descriptions still say the link goes directly between them.

I found no MTU problem on the backbone. The bb04 and bb06 core ports are 9100 and the access ports are 1600.

I couldn't confirm that the customer's two lines take different physical routes.

Next steps, which I couldn't do with read-only access:
- Escalate ACC-001 to Carrier-A, and ask whether the line shares fibre with the other lines.
- Get the customer to raise the switch ports to at least 1600, or lower ce01 and ce02 eth2 to 1500 and clamp TCP MSS.
- Correct the interface descriptions on ce01 and ce02.

My confidence is about 0.6.
