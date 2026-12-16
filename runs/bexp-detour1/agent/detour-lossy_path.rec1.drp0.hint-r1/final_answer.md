<!-- cost_usd=0.5341305 turns=38 duration_ms=70098 -->
I submitted a diagnosis, but I did not find where the packet loss is, so confidence is low (0.35).

**What I confirmed**
- The Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) is down. Zabbix shows link-down problems on both ends from about 00:35:23Z.
- That line was flapping before it dropped. The IS-IS adjacency went down at 00:32:15, came up at 00:34:20 and went down again at 00:35:20.
- Both ce01 BGP sessions (to bb01 and bb02) dropped at 00:32 on hold-timer expiry and came back at 00:33.
- ce01 now reaches the backbone only through the interlink to ce02, then ce02's line (ACC-002) to bb04.

**What I could not find**
- Interface errors and discards are 0 on ce01, ce02 and bb03 to bb06. The optical ports and the two transport services I could see are up.
- I had no ping tool, so I couldn't reproduce the one-in-six loss. Loss at every packet size points to a lossy or flapping segment on the failover path, not an MTU problem.
- The Ciena inventory has nothing specific to this customer. I couldn't check whether the two Carrier-A lines share a fibre or duct route.
- NetBox records the ce01-ce02 interlink as passing through customer switches sw1.custa-s1 and sw2.custa-s1. Those are 1G, MTU 1500 ports on a 10G, MTU 1600 path. The changelog entries are timestamped after the ticket time, so I don't trust them. If the path is real, the loss could be there.

**For the engineer on duty**
1. Escalate ACC-001 to Carrier-A, and ask for the physical route of both lines.
2. Run a finished, multi-size ping test hop by hop (ce01 to ce02, then ce02 to bb04).
3. Check ACC-002 optics and CRC counters, since all traffic is on that one line now.
4. Verify the interlink cabling and the customer switches.

The unrelated BGP peers that Zabbix shows as down look separate from this ticket.
