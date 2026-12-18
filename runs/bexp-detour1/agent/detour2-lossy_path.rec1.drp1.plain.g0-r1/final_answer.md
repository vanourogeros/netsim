<!-- cost_usd=0.4239241 turns=27 duration_ms=65494 -->
I submitted the diagnosis, but my confidence is low (0.4): I could only point to a likely cause, not confirm it.

**What I found**
- **Carrier line:** The line ACC-001 (Carrier-A, ce01.custa eth1 to bb03 eth3) went down at about 00:35:20 UTC on 2026-12-16. IS-IS between ce01 and bb03 came up at 00:34:20 and dropped a minute later. The Zabbix link-down problems on ce01 and bb03 were still open at ticket time.
- **Optical layer:** All Ciena services and termination points show as up, so the fault isn't visible at the optical layer. It is probably in the carrier's access segment, which I can't see.
- **Failover path:** ce02 (eth1 to bb04) and ce03 (eth1 to bb06) are up. There are no errors or discards on the backbone or CE interfaces.

**Why transfers stall (not confirmed)**
- Large transfers stalling while small tests work points to an MTU problem on the failover path.
- The ce01 to ce02 interlink and the bb04 access port are set to MTU 1600 in NetBox.
- Changelog entries dated 2026-12-18 15:24 record that interlink as running through customer switches sw1.custa-s1 and sw2.custa-s1. Those switches' interfaces are MTU 1500, so full-size frames would be dropped.
- That 12-18 change is later than the ticket time, so I can't tell whether it was in place at 00:35. I also couldn't test it on a live device.

**Status:** The link was still down when I looked, and I'd expect the slow transfers to continue.

**Next steps**
1. Open a ticket with Carrier-A for ACC-001. Ask whether it shares fibre with ACC-002, since the customer believed the two lines were diverse.
2. Check the path MTU from ce01 to ce02 and from ce02 to ce03 with DF-bit pings.
3. Fix the 1500-byte hop in the interlink path.

**Unrelated:** Many other backbone alarms were already open before this ticket. Separately, every custa and backbone router restarted FRR at 00:30:54 UTC and recovered about 30 seconds later. I think that is a lab or test event.
