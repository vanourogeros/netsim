<!-- cost_usd=0.1810549 turns=28 duration_ms=39312 -->
I found no fault on our side, so I can't say what is slowing the two universities down.

Glassmere (GMU) and Fernvault (FVI) share one service, the ELAN "LOOM_FABRIC" (VLAN 2248). It runs over the West_Arc ring, which goes mux-ash → mux-ivy → mux-yew → mux-elm and back to mux-ash. GMU connects at mux-ash and FVI at mux-elm. A third customer, TSU, is also on the ELAN, at mux-ivy.

Everything I could check is healthy:
- **Customer LAGs:** both are up, and so are all four member ports.
- **Ring links and ports:** all four links and their eight ports are up.
- **Ring state:** idle. One port is blocking on mux-yew, which is normal for an idle ring. I saw no protection switch and no ring fault.
- **NetBox changelog:** nothing relevant. It only shows inventory being loaded at ticket time.

The controller has no performance data, such as errors, utilisation or optical power. I can't tell whether the slowness is still happening, and the shared ELAN and ring are only candidates for the cause. Confidence is low (0.25).

I submitted the diagnosis with these next steps:
- **Counters:** pull error, discard and utilisation counters and optical power for the LAG members and ring ports on all four muxes, covering the period since this morning.
- **Ring events:** check the West_Arc ring event history since this morning for switches or flaps.
- **ELAN 2248:** look for MAC flapping or broadcast storms, and ask whether TSU is also seeing slowness.
- **Customers:** ask GMU and FVI for the affected paths, times and test results, to rule out their own side.

NetBox also has no tenant-to-circuit mapping for either customer. I matched them to ports from the controller labels (gmu_aq_07/08_loom and fvi_er_03/04_loom).
