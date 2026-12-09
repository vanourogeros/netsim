<!-- cost_usd=0.43351280000000003 turns=32 duration_ms=48614 -->
I've submitted a diagnosis, but I only partly found the cause, and my confidence is about 0.45.

**Confirmed:**
- The line from ce01.custa eth1 to bb14 (circuit ACC-001, Carrier-A) went down at about 19:14:59 UTC. The IS-IS adjacency and the LDP session to bb14 were lost, and bb14 logged "Network is down" on its side.
- ce01 failed over onto the interlink to ce02 as designed, so traffic now leaves through ce02's line to bb21. The line was still down at 19:18.
- IS-IS, LDP and all BGP sessions are up on both CEs, and there are no active alerts.

**Not confirmed:** why only some traffic passes. The leading suspects are:
- **Interlink MTU:** the interlink has "no isis hello padding" on both ends, which would hide an MTU mismatch. ce01's eth2 shows small intermittent tx drops. NetBox says MTU 1600, but I couldn't see the live value.
- **Shared backbone path:** the two lines may share a path or node between bb14 and bb21. NetBox has no circuit terminations to confirm either way.
- **Stale routes on ce01:** it has 169 IS-IS routes in the RIB against 168 in the FIB, and zebra logged nexthop-uninstall errors at 19:17.

I also found no flows between the two customer LANs (172.20.1.0/24 and 172.21.1.0/24) in the last two minutes, so I couldn't observe the failing traffic directly.

**Next steps for you:**
1. Open a fault with Carrier-A on ACC-001.
2. Run a don't-fragment ping across the ce01–ce02 interlink, e.g. `ping -M do -s 1472`, and remove "no isis hello padding".
3. Check whether the two lines really are diverse.
4. Compare ce01's route table with the kernel table.
5. Ask the customer which specific flows fail.
