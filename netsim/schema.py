"""Telemetry schema shared by the emulator (N) and the simulator (N-hat).

Every telemetry stream is a JSONL file under runs/<id>/telemetry/. Both
backends must emit exactly these records so that the same rho / agent code
reads either one. `ts` is always epoch seconds (float, UTC); node and
interface names are the ones in ground_truth.json.
"""
import json
import os

NUM = (int, float)

SCHEMA = {
    # Cumulative per-interface counters (ifTable-like), polled periodically.
    "counters": {
        "ts": NUM, "node": str, "if": str,
        "oper": str,                      # "up" | "down"
        "rx_bytes": int, "rx_packets": int, "rx_errors": int, "rx_dropped": int,
        "tx_bytes": int, "tx_packets": int, "tx_errors": int, "tx_dropped": int,
        "tx_discards": int,               # egress queue drops (ifOutDiscards)
        "tx_backlog_bytes": int,          # instantaneous egress queue depth
    },
    # Sampled flow records, one per (exporter, ingress interface, 5-tuple, export).
    # packets/bytes are the *sampled* counts; multiply by `sampling` to estimate.
    "flows": {
        "ts": NUM, "node": str, "in_if": str,
        "src": str, "dst": str, "sport": int, "dport": int, "proto": int,
        "tos": int, "tcp_flags": int,
        "packets": int, "bytes": int,
        "t_first": NUM, "t_last": NUM,
        "sampling": int,
    },
    # Central syslog, one record per message.
    "syslog": {
        "ts": NUM, "node": str,
        "facility": int, "severity": int,
        "program": str, "pid": (int, type(None)),
        "msg": str,
    },
    # Device metrics, Prometheus-style samples polled with the counters:
    # daemon_up{daemon}, ha_state{state}, ospf_neighbor{neighbor_id,iface,state,peer_host},
    # ospf_neighbors_total, bgp_peer_up{peer}, route_total{proto,table=rib|fib} (as zebra
    # reports it), kernel_route_total{proto} (the kernel FIB), tunnel_status{tunnel,...}
    # (0 up, 1 slow: loss > 20%, 3 down), tunnel_loss_pct, tunnel_rtt_ms,
    # line_probe_up{line_id,iface,target}, line_probe_rtt_ms.
    "metrics": {
        "ts": NUM, "node": str, "name": str, "labels": dict, "value": NUM,
    },
    # Active probes: one record per echo request (reply or timeout).
    "probes": {
        "ts": NUM, "src": str, "dst": str, "dst_ip": str,
        "seq": int, "ok": bool, "rtt_ms": (int, float, type(None)),
    },
}

STREAMS = tuple(SCHEMA)


def validate(kind, rec):
    """Return a list of problems with one record (empty if valid)."""
    spec = SCHEMA[kind]
    errs = [f"missing {k}" for k in spec if k not in rec]
    errs += [f"unexpected {k}" for k in rec if k not in spec]
    for k, t in spec.items():
        if k in rec and (not isinstance(rec[k], t) or
                         (isinstance(rec[k], bool) and t is not bool)):
            errs.append(f"{k}: bad type {type(rec[k]).__name__}")
    return errs


def check_run(run_dir):
    """Validate every telemetry stream of a run. Returns {kind: summary}."""
    out = {}
    for kind in STREAMS:
        path = os.path.join(run_dir, "telemetry", f"{kind}.jsonl")
        s = {"records": 0, "invalid": 0, "first_error": None, "t_min": None, "t_max": None}
        if os.path.exists(path):
            with open(path) as f:
                for n, line in enumerate(f, 1):
                    try:
                        rec = json.loads(line)
                        errs = validate(kind, rec)
                    except ValueError as e:
                        rec, errs = {}, [str(e)]
                    s["records"] += 1
                    if errs:
                        s["invalid"] += 1
                        s["first_error"] = s["first_error"] or f"line {n}: {errs[0]}"
                    elif s["t_min"] is None:
                        s["t_min"] = s["t_max"] = rec["ts"]
                    else:
                        s["t_min"] = min(s["t_min"], rec["ts"])
                        s["t_max"] = max(s["t_max"], rec["ts"])
        out[kind] = s
    return out
