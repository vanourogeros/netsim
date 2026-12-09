<!-- cost_usd=0.3540609 turns=23 duration_ms=40016 -->
I've submitted the diagnosis. The cause is the ACC-001 line (ce01:eth1 to bb03:eth3, Carrier-A), which went down at about 18:55:37 and was still down at 18:57:37. Confidence is moderate, because I had no live show commands.

- **Why failover is incomplete:** ce01 now reaches the backbone only through the interlink to ce02 and then ce02's own line (ACC-002) to bb04. Both lines are from the same carrier and land on adjacent ring routers (bb03 and bb04), so they are not really diverse.
- **Disturbance around the event:** FRR restarted on ce01, ce02, bb03 and bb04 at about 18:54:22. ce01's BGP sessions to bb01 and bb02 then hit hold-timer expiries and resets, and they only re-established at about 18:56:52. IS-IS and LDP on the ce01–ce02 interlink only came up at about 18:56:50. In that gap there was no usable path, which fits "some traffic passes, much does not".
- **Interlink under load:** it now carries bursts of up to about 20 Mbps and shows repeated tx drops and queue backlog on both ends (eth2).
- **Not found:** I did not find one definite cause for the partial loss, so it is a likely cause, not a proven one. I also could not tell whether the loss is still happening now.

Next steps, in order:
1. Raise ACC-001 with Carrier-A and ask whether it shares a duct or exchange with ACC-002.
2. Run live checks of IS-IS, LDP and routes on ce01, ce02, bb03 and bb04.
3. Review MTU, drops and capacity on the interlink.
4. Find out why FRR restarted on those four routers at 18:54:22.
5. Get the exact failing flows from the customer.

No monitoring alerts were raised in the last 24 hours, even though the carrier link was down, so alerting needs checking too.
