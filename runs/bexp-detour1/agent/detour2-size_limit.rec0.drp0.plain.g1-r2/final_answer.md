<!-- cost_usd=0.408873 turns=33 duration_ms=63245 -->
I submitted the diagnosis with low confidence (0.4). I confirmed the outage, but I did not find the cause of the partial loss.

**Confirmed**
- The access line ACC-001 (Carrier-A, ce01.custa eth1 to bb03 eth3) dropped at about 00:32:15Z.
- ce01's BGP sessions to bb01 and bb02 timed out and came back at 00:33:17–30. Its traffic now goes over the interlink to ce02, then ACC-002 to bb04.
- Everything I can see on that backup path is up with no errors or discards: ce02, bb04, bb05, bb06 and the 6500 optical client and line ports.

**Inferred, not verified**
- The pattern is that some traffic passes and much does not, while the firewalls are healthy and the BGP and IS-IS sessions stay up. That fits a selective drop on a hop I can't see.
- The likeliest candidates are an MTU limit on the Carrier-A or optical segment, or a degraded member of a hashed path.
- The carrier line and the optical transport are the hops my counters can't clear.
- All three access lines are recorded under Carrier-A, so the two lines may not be as diverse as the customer believed.

**What would confirm it**
- Run DF-bit size-sweep pings across several flows from ce01/ce02 to ce03.
- Get optical PM data and the full service trail from Ciena; the trail call returned a truncated response.
- Ask Carrier-A about ACC-001 and ACC-002.

**Still ongoing?** The ACC-001 outage was still open at the snapshot, so traffic is still on the backup path. I can't say whether the partial loss continues, because I have no counter evidence of it.

The other open Zabbix problems for unrelated CPEs and the mass FRR restart at about 00:31Z are in the submission as unrelated findings.
