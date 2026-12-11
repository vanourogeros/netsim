<!-- cost_usd=0.4026449000000001 turns=30 duration_ms=58562 -->
I've submitted the diagnosis, but my confidence is low (0.3). I found the failed line but not why failover is incomplete.

- **Failed line:** Carrier-A access line ACC-001 (ce01.custa eth1 to bb03 eth3) went down at about 11:17:51 UTC. Both ends show the interface down and the IS-IS adjacency dropped. It is still down, with no recovery event.
- **Other lines:** ACC-002 (ce02 to bb04) and ACC-003 (ce03 to bb06) are up. So is the interlink between ce01 and ce02.
- **Possible cause of the partial loss:** ce01's interlink port to ce02 (eth2) shows outbound discards of about 3 to 6 per second. ce02's side shows none. That fits "some traffic passes, much does not", but I did not verify whether it is congestion or something else.
- **Possible shared route:** the core services bb04-bb05 and bb04-bb06 both run through the same EAP7 and AAM7 optical shelves, so the two lines may not be as diverse as the customer was told. The optical layer shows everything up, and the service trail query failed, so I couldn't confirm a shared fibre or shelf.

I submitted five recommended actions:
- Open a fault with Carrier-A for ACC-001 and ask about the physical route.
- Verify route diversity of the three lines.
- Check the ce01 interlink discards and queue settings.
- Test with large packets end to end.
- Re-run the optical trail query.

Separately, bb06's link to ce047.org029 (another customer) dropped about 80 seconds later. It may be unrelated, but it is worth checking for a shared route.
