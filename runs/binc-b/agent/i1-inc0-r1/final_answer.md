<!-- cost_usd=0.6786380000000001 turns=43 duration_ms=92974 -->
There are two problems. ce01.custa's carrier line is down, and the failover path is losing traffic inside our own core at bb05. Both are still ongoing.

**1. Line down (the trigger).** Line ACC-001 (Carrier-A, ce01.custa eth1 to bb03 eth3) went down at 11:17:51 UTC and is still down. ce01 failed over correctly through its link to ce02.custa, whose line to bb04 works. So the second line is fine, and the "different routes" question isn't the issue.

**2. Why so much traffic fails.** This affects traffic from the ce03 site to the ce01 site:
- bb06 splits that traffic between two equal paths, one via bb04 and one via bb05. The bb04 path works.
- bb05's routing table is correct: it should send this traffic to bb04. But it actually sends it out eth3, the port facing **another customer's router (ce04.custb)**.
- The interface counters show this clearly. At 11:18:54, 13.69 Mb/s came into bb05 from bb06 and 13.62 Mb/s went out to ce04.custb, while only 0.05 Mb/s went on to bb04. Later samples match the same way.
- ce03 sends 12–25 Mb/s but ce02 receives only about 1–2 Mb/s. That fits the customer's report that some traffic passes and much does not.
- Most likely bb05 has a stale or corrupt MPLS forwarding entry for incoming label 34, left over from re-routing after the line failure. I couldn't confirm this directly because the bb05 label-table commands timed out.

There are no interface errors anywhere, all core links and routing sessions are up, and the optical layer is clean.

**What to do:**
- Raise a fault with Carrier-A on ACC-001.
- Quick relief: take bb05 out of the path, for example by raising the routing cost on the bb06–bb05 link, so traffic only goes via bb04.
- Then check bb05's MPLS forwarding table and label bindings for label 34. Re-sync label distribution on bb05, or restart its routing processes in a maintenance window.
- Treat this as a security incident too: custa traffic has been delivered to custb's router. Inform security and both account owners.
- After the fix, check that what ce03 sends matches what ce02 receives, and that traffic towards ce04.custb drops back to normal.
