<!-- cost_usd=0.3653508 turns=28 duration_ms=50405 -->
I've submitted the diagnosis, but it only partly answers the ticket. The carrier outage is confirmed. I couldn't confirm why traffic between the two sites only partly passes.

- **Confirmed:** ce01.custa's Carrier-A line (ACC-001, ce01 eth1 to bb03 eth3) has been down since about 11:17:51Z and is still down. bb03 and ce01 both logged the IS-IS adjacency dropping, and Zabbix shows both ends down.
- **Failover looks healthy at the control plane:** The ce02 line (via bb04) and the ce03 line (via bb06) are up with no errors. All BGP sessions from ce01, ce02 and ce03 to bb01 and bb02 are Established, and traffic is moving onto the two surviving lines. The optical controller shows nothing wrong.
- **Likely lead, not tested:** NetBox shows the ce01 and ce02 interlinks to the customer switches at MTU 1600 on the routers but 1500 on the switch ports. That would drop full-size frames from ce01 once it relies on that path, which fits "some passes, much doesn't." I couldn't test it on the devices. The NetBox changelog entries for those interfaces are timestamped 23:33Z, later than the ticket time, so they may not be real changes.
- **Unrelated:** bb06 eth128 to ce047.org029 went down at 11:19:13Z. ce03's line on bb06 stayed up, so I don't think it's connected.

I put my confidence at 0.4. Next steps:
- Raise a fault with Carrier-A for ACC-001.
- Ask Carrier-A for the physical routes of all three lines, to check they are really diverse.
- Test large DF-bit pings between the sites to confirm or rule out the MTU mismatch.
