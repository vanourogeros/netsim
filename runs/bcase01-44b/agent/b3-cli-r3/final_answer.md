<!-- cost_usd=0.5035000000000001 turns=30 duration_ms=45055 -->
The primary carrier line, ACC-001 (ce01:eth1 to bb14:eth3), has been down since about 19:15 UTC. I've submitted the diagnosis, and the problem looks ongoing, but I couldn't confirm what is breaking the traffic that still fails.

- **What failed:** ce01's IS-IS adjacency to bb14 dropped at 19:14:59, and eth1 shows oper-down from 19:15:00. bb14 has no neighbour on eth3 either, so the fault is on the line or that port.
- **Current state:** ce01 now has only the interlink to ce02, so all its traffic goes through ce02 and ACC-002 (bb21). That second path looks healthy: ce02's IS-IS and BGP sessions are up, and bb21 shows no errors or drops.
- **Restarts:** ce01, ce02 and bb14 all restarted FRR at about 19:13:25, about a minute and a half before the drop. I couldn't establish whether that is related.
- **Partial loss:** ce01's eth2 (the interlink) shows sporadic tx drops. ce02's side and bb21 show none. That could explain some traffic passing and some not, but I couldn't prove it. The network was also still reconverging at pickup, since BGP and IS-IS routes were only 3–4 minutes old.
- **Shared path:** NetBox lists the two lines as separate circuits, and I found no record of a shared risk. I can't say whether they share a path. Carrier-A should be asked.
- **Monitoring gap:** no alerts exist for the last 24 hours, even though the line is down.

Next steps:
1. Open a case with Carrier-A on ACC-001 and ask about any path shared with ACC-002.
2. Check the bb14:eth3 port and the ce01 eth1 link.
3. Find out why the three routers restarted FRR.
4. Test large packets across the interlink.
5. Fix the missing alert.

I put confidence at 0.6.
