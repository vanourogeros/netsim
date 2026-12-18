<!-- cost_usd=0.7001241000000001 turns=45 duration_ms=97290 -->
**Diagnosis submitted. I confirmed the outage but not why transfers are slow, so confidence is only 0.4.**

**What's confirmed**
- The Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) is down. It is still down at ticket time (2026-12-16 00:37Z).
- The IS-IS adjacency between ce01 and bb03 dropped at 00:32:15Z, came back at 00:34:20Z and dropped again at 00:35:20Z. Zabbix link-down triggers are open on both ends.
- Failover runs over a single path: ce01, the interlink to ce02, then ACC-002 (ce02 to bb04). The routing works. ce02 reaches ce01's loopback with metric 510.

**What I couldn't explain**
- I found no cause for the slow, stalling transfers.
- The backbone and ce02 interfaces show no errors or discards. The Ciena optical ports and services I checked are all up.
- The interlink carries only about 2–4.5 Mbps, so it isn't saturated.
- The logs only reach back to about 00:30Z, when the lab restarted, so the outage is less than 5 minutes old in the data I have.
- NetBox has no duct or shared-risk data, so I can't confirm the two lines really take different routes. A shared carrier segment is a hypothesis, not a finding.

**Next steps**
- Open a ticket with Carrier-A. Ask for the cause of ACC-001's outage and flapping, and for the physical routes of both lines.
- Run MTU and throughput tests between the two customer sites over the failover path.
- Check optical levels and errors on both access lines.
- Check for QoS or shaping on ACC-002.

NetBox changelog entries dated 2026-12-18, after the frozen ticket time, show the ce01/ce02 interlinks re-documented as going through the customer switches sw1 and sw2. Those switches are at MTU 1500 while the CE ports are at 1600. The live devices showed a direct interlink at 1600, so I didn't treat this as the cause, but it is worth checking.
