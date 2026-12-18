<!-- cost_usd=0.2225791 turns=29 duration_ms=45825 -->
I've submitted the diagnosis. The outage is confirmed, but the MTU cause is only inferred, so my confidence is about 50%.

- **Confirmed:** Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 00:32:15Z on 2026-12-16 and is still down. ce01 dropped its IS-IS adjacency to bb03 and its BGP sessions expired, then re-established by 00:33:30. Traffic now takes ce01, then ce02, then ACC-002 to bb04, then the bb04–bb06 core link, then ACC-003 to ce03.
- **MTU on our devices is fine:** every interface I could read on that path is MTU 1600 (the bb04–bb06 core link is 9100), and NetBox has no backbone interface below 1600.
- **Inferred:** large packets are being dropped at a hop I can't see. The likely candidates are the Carrier-A access lines (ACC-002 or ACC-003) and the optical segment between bb04 and bb06. ACC-001 and ACC-002 may also share carrier infrastructure, which would fit the failover being incomplete.
- **How to confirm:** run don't-fragment pings at increasing sizes hop by hop, and ask Carrier-A for the supported MTU on ACC-002 and ACC-003. I couldn't run pings myself because the router command library has no ping command. The Ciena trail query also failed with "response truncated".

The recommended actions also cover restoring ACC-001 and clamping MSS or MTU on the failover interfaces as a stopgap. Many unrelated Zabbix problems are open, including BGP peers down for other customers and several link-down alarms, but none involve custa. I did not look into them.
