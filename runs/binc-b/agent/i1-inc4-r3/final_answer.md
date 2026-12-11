<!-- cost_usd=0.15480850000000002 turns=10 duration_ms=26031 -->
Customer B's site is down because the BGP process (bgpd) on their router ce04.custb crashed at 11:28:51 UTC and won't start again. It's still down now.

**Evidence:**
- **The crash:** at 11:28:51, ce04's logs show the BGP process disconnecting ("read returned EOF") and 4 BGP routes being removed from its routing table.
- **The alarms:** at the same moment, bb01 and bb02 logged "Peer closed the session" for 10.255.1.4. That raised the BGP alarms on the ticket.
- **Failed restarts:** the router's own process monitor (watchfrr) tried to restart bgpd at 11:28:56 and again at 11:29:57. Both attempts logged "Failed to start bgpd!".
- **Live check:** at 11:30:11, `show bgp neighbor 10.255.0.1` on ce04 returned "bgpd is not running".
- **Underlay is fine:** the access link (eth1 to bb05) is up with no errors, IS-IS and LDP are up, and ping works. That's why the line looks up to the customer while their routes are missing. This is a software fault on the router, not a line or backbone problem.

**Recommended next steps:**
1. Someone with change rights needs to restart bgpd by hand, after checking why it won't start: the FRR logs, any crash dump, the BGP config and the runtime files in /var/run/frr.
2. After the restart, confirm the sessions to bb01 and bb02 come up and the customer's prefixes are advertised again.
3. If it crashes again, collect the crash dump for the vendor and consider moving off FRR 10.5.0.
4. In the meantime, ce05.custb (the customer's other router) still has BGP up and might carry their traffic.

**Other findings:**
- All the FRR routing processes were restarted on bb01, bb02, bb05, ce04 and ce05 at about 11:16. Everything recovered within about a minute.
- ce03.custa lost BGP to bb01 and bb02 from 11:21 to 11:22, now recovered.
- Zabbix still shows ce04's own BGP sessions as Established because that data stopped updating at 11:28:49, so the monitoring wrongly looks healthy from the router's side.
