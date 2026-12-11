<!-- cost_usd=0.2019049 turns=19 duration_ms=36447 -->
I've submitted the diagnosis, but only one part of it is confirmed. My confidence is about 0.4.

- **Confirmed:** The access line between ce01.custa eth1 and bb03 eth3 (circuit ACC-001) went down at 11:17:51Z and is still down. The IS-IS adjacency dropped on both ends, and ce01 eth1 shows no traffic. The BGP sessions from the three Custa routers to bb01 and bb02 had come back up at 11:17:03, so BGP isn't what failed. I found no optical alarm. The Ciena controller shows its services and ports up, and I couldn't map ACC-001 to an optical service.
- **Likely cause of the partial failover, not proven:** NetBox shows the ce01 to ce02 interlink (eth2 on both) now runs through customer switches, sw1 and sw2.custa-s1. Their ports are 1000base-T at MTU 1500, while the CE ports are 10G at MTU 1600. If large packets are being dropped there, it would explain why some traffic passes and much doesn't. It would also mean the two lines aren't independent.
- **Caveat:** The changelog entries are time-stamped 23:33Z, which is after the ticket time. I treated that part with caution and ran no live MTU or ping test.

Recommended next steps:
1. Restore ACC-001 and ask the carrier for its fault status.
2. Run a large don't-fragment ping between ce01 and ce02 over eth2, and check the MTU on both customer switches.
3. Align the MTU end to end, or restore the direct ce01 to ce02 cable.
4. Check with the carrier that the three lines really take diverse routes.

The Zabbix problem list also holds many unrelated open items, such as other customers' BGP sessions down and several CE link and ping failures. I noted them in the submission but didn't investigate.
