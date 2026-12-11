<!-- cost_usd=0.3022849 turns=24 duration_ms=47812 -->
I submitted the diagnosis. The root cause is probably a carrier-side line fault, but I couldn't confirm the shared-path part.

**What I found**
- **The failed link:** The Carrier-A line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 11:17:51Z. Both ends logged the IS-IS adjacency dropping and Zabbix shows 0 traffic. The line itself is down. The firewalls are not the cause.
- **A second failure nearby:** About 80 seconds later, bb06's link to ce047.org029, a different customer, also went down. I suspect a shared carrier-side path such as a common duct or fibre. NetBox has no conduit data, and the optical service-trail queries failed, so this is an inference.
- **Why failover is incomplete:** ce01 now reaches the backbone only through the ce01–ce02 interlink and the bb04 line. ce01's interlink port shows outbound discards, so the surviving path looks overloaded. The ce02 and ce03 access lines show no errors.
- **Not the cause:** All routers restarted their routing daemons at about 11:16:30Z, and BGP was back by 11:17:05Z, before the link failed.

**Status:** The problem is probably still ongoing. The ACC-001 link was still down at the last poll. I couldn't check live device state, because the ISIS command on ce01 timed out.

**Next steps**
- Raise ACC-001 with Carrier-A and ask whether it shares a path with the bb06 ce047 link.
- Check the optical layer for alarms.
- Re-check routing on ce01, ce02 and ce03 once the device timeout clears.

My confidence is 0.55.
