<!-- cost_usd=0.9276126 turns=48 duration_ms=98621 -->
**The problem is not over: site aab (172.16.3.0/24) is down as of 00:32:52.** The ticket names no site, so I reviewed all of them, with telemetry from about 00:04.

## Act now: site aab
| Time | Event |
|---|---|
| ~00:30:20, 00:31:00, 00:31:40 | `aab-1` (primary) restarted three times, with VRRP failing over to `aab-2` and back. This fits "several short interruptions". |
| 00:31:27 | `ospfd` died on `aab-2` (backup) and still fails to start, so there is no working failover. |
| ~00:32:20 to now | `aab-1` is VRRP master with 123 OSPF routes in its routing table but **none in the forwarding table**. Probes from `host1` to `host3` show 100% loss. |

1. **Restore routing on `aab-1`.** Restart FRR in a controlled way, then check that about 117 OSPF routes are installed and `host3` answers.
2. **Fix `ospfd` on `aab-2`** before relying on it or forcing a failover.
3. **Find out why `aab-1` keeps restarting.** Telemetry doesn't show whether it is power, hardware or software. Consider disabling preemption until it is stable.

## Other findings
| Device | Issue | State | Impact |
|---|---|---|---|
| `aac-1` | All OSPF routes dropped from the forwarding table, 00:23:15–00:26:15 | Recovered, cause unknown | Site aac unreachable for about 3 minutes |
| `hq-2` | ISP line LINE-0021 drops for 10–15 s about every minute | Ongoing | None seen, as it is the backup, but HQ redundancy is unreliable |
| `baj-1` | MTU on `gre102` is 1400 against 1476 on the `bal-1` side; OSPF stuck since 00:25:53 | Ongoing | Other paths remain |
| `bag-1` | Intermittent tunnel loss, about 00:15:40–00:18 | Cleared; origin is my inference | A few percent probe loss |
| `bab-2` | `ospfd` crash, 00:14:02 to about 00:15:35 | Recovered | None expected (backup) |
| `aaa-2` | Restart, about 00:13:40–00:14:12 | Recovered | None expected (backup) |

## For the customer
Don't close the ticket as resolved. Ask which sites and times their users reported, because both aab and aac had real outages. I submitted the diagnosis as **ongoing**, with confidence 0.65. The faults themselves show clearly in the data, but which of them the customer meant, and what caused the `aab-1` and `aac-1` problems, are less certain. I made no changes to any device.
