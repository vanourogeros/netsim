<!-- cost_usd=0.256486 turns=13 duration_ms=31557 -->
bb05 restarted unexpectedly at about 11:31:26 UTC and came back about 35 seconds later. Everything had recovered by 11:32:45, so nothing is still broken and there's no urgent fix to make, but the cause of the restart is still unknown.

**What happened**
- **11:31:26:** bb01 and bb02 reported that bb05 closed its BGP sessions. At the same moment, the links from bb04, bb06 and ce04.custb to bb05 went down, and bb05 stopped answering ping.
- **11:32:01:** bb05 came back with all its routing processes freshly started. Its uptime was only 61 seconds when I picked up the ticket, so the whole router restarted, not just the routing software.
- **Before the restart:** bb05 logged nothing beforehand, so it went down abruptly, most likely a crash, power loss or forced restart. NetBox shows no change around that time that would explain it.
- **Who was affected:** only ce04.custb, the one customer router connected only through bb05. Its BGP sessions to bb01 and bb02 were down from about 11:31:33 to 11:32:38.

**What's still open**
- Find out why bb05 restarted: check its console, crash dumps and power supply logs. Then watch it for a repeat. If it happens again, consider giving ce04.custb a second connection so it doesn't depend on bb05 alone.
- ce04.custb also had a separate problem just before this. Its own BGP software crashed at 11:28:51, two automatic restarts failed, and it only came back at 11:30:27. That deserves its own follow-up with whoever runs that router. Counting both, the customer had two short outages: 11:28:51–11:30:29 and about 11:31:26–11:32:38.
- None of the alarms still open in Zabbix are connected to bb05. They are older customer BGP and link problems.

I've submitted the diagnosis with 0.85 confidence.
