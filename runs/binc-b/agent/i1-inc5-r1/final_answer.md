<!-- cost_usd=0.2657197 turns=14 duration_ms=34921 -->
bb05 went completely down for about 35 seconds at 11:31:26 UTC and came back by itself. Everything has recovered and nothing is broken now. What caused the restart still needs to be found.

**What happened (UTC):**
- **11:31:26:** bb05 went offline. All its links dropped at once (to bb04, bb06 and the customer router ce04.custb), the route reflectors bb01 and bb02 saw "Peer closed the session", and bb05 stopped answering ping. Everything failing together means the whole box went away, not one link.
- **11:31:33:** ce04.custb (customer B) connects only through bb05, so it lost its BGP sessions to bb01 and bb02 and was cut off.
- **11:32:01:** a fresh routing process on bb05 found all daemons down, restarted them all and reloaded the configuration. Its routing links to bb04, bb06 and ce04 were back within a second.
- **11:32:37 to 11:32:46:** bb05's BGP to bb01 and bb02 came back, and ce04's BGP came back at 11:32:38. All alarms had cleared by about 11:32:49.
- **Now (11:33:01):** I checked on bb05 that both BGP sessions are up with 5 routes each. The only open Zabbix problems are old ones on unrelated customer routers.

**Customer impact:** the ce04.custb site was down for about 70 seconds (11:31:26 to 11:32:38).

**Still to do:**
1. **Find the cause.** bb05's logs show nothing between 11:17 and the drop: no error and no crash dump. The process supervisor itself was restarted, so the likeliest causes are a reboot of the node or its container/VM, or a manual restart. Check the host logs, the container exit code or out-of-memory kills, and the change calendar.
2. **Tell customer B** about the 70-second outage.
3. **Review ce04.custb's single connection.** It only reaches the network through bb05, so any bb05 problem takes it offline.

**Separate issue on ce04.custb:** its BGP process crashed at 11:28:51, and automatic restarts failed until 11:30:26. That cost the same customer about 1.5 minutes of BGP just before the bb05 drop, but it is unrelated and worth its own look. I also saw short, already-recovered flaps on bb03 to ce01.custa (11:17–11:19) and bb06 to ce03.custa (11:21–11:22).
