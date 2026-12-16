<!-- cost_usd=0.4564581999999999 turns=33 duration_ms=67485 -->
I've submitted the diagnosis, but I only found half of the problem. I couldn't find where the packets are being lost, so my confidence is low (0.3).

- **Link outage (confirmed):** ce01.custa eth1 to bb03 eth3 went down at about 00:35:20 UTC. It flapped earlier: IS-IS dropped at 00:32:15 and came back at 00:34:20. The Zabbix problem was still open at 00:37, so the line is still down and traffic is on the backup line (ce02 to bb04 to bb06 to ce03).
- **Packet loss (not located):** The customer's 1-in-6 loss points to a degraded link or a shared segment on the backup path. Zabbix shows zero errors and zero discards on the core interfaces, and the optical services I could see are all up. The device `show interfaces` output has no packet counters.
- **Most likely area:** The failover traffic goes bb04 to bb05 to bb06, not over the direct bb04-bb06 link. I suspect that chain, or a fibre shared with the failed line. This is a hypothesis, not a confirmed cause.

Next steps:
1. Run an extended ping from ce02 to ce03 at several packet sizes, and per-hop tests, to find the lossy hop.
2. Check optics (FEC/BER, optical power) on the bb04-bb05, bb05-bb06 and bb04-bb06 links.
3. Ask the carrier and optical team whether the ce01-bb03 line shares a fibre with the backup path.
4. Raise the line outage on ce01 eth1 with the carrier.

I also noted other findings in the submission, including many unrelated CPE BGP and link-down problems that have been open for days or weeks.
