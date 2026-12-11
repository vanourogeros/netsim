"""Log store with the research network's schema, on a real ClickHouse.

Tables in database `default`, as in data/belnet operations/README:
  la_logs         log_id, event_type_id, network_name, device, timestamp, message, field_values, fields
  la_event_types  event_type_id, label, pattern, field_labels
  la_logs_hourly  bucket, network_name, event_type_id, device, logs_count
Event types are mined from the messages (numbers, addresses and ids masked).
Only logs up to the run's analysis time are loaded. One run is loaded at a
time (a marker table records which); sessions on the same run share it.
"""
import json
import os
import re
import urllib.parse
import urllib.request
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAX_ROWS = 500
NETWORK = "backbone"

_MASK = [(re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}(?:/\d+)?\b"), "<ip>"),
         (re.compile(r"\b[0-9a-f]{2}(?::[0-9a-f]{2}){5}\b", re.I), "<mac>"),
         (re.compile(r"\[[A-Z0-9]{5}-[A-Z0-9]{5}\]"), ""),
         (re.compile(r"\b0x[0-9a-f]+\b", re.I), "<hex>"),
         (re.compile(r"\b\d+\b"), "<n>")]
_IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
_IF = re.compile(r"\b(?:eth|gre|lo)\d*\b")


def _env():
    out = {}
    with open(os.path.join(ROOT, ".clickhouse.env")) as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                out[k] = v
    return out


class ClickHouse:
    def __init__(self, db="default"):
        e = _env()
        self.url, self.pw, self.db = e["CH_URL"], e["CH_PASSWORD"], db

    def q(self, sql, data=None, readonly=False, fmt=None):
        params = {"user": "netsim", "password": self.pw, "database": self.db}
        if readonly:
            params.update(readonly="1", max_result_rows=str(MAX_ROWS + 1), result_overflow_mode="break",
                          max_execution_time="20")
        if data is not None:
            params["query"] = sql
            body = data
        else:
            body = (sql + (f" FORMAT {fmt}" if fmt else "")).encode()
        req = urllib.request.Request(self.url + "/?" + urllib.parse.urlencode(params), data=body, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode()
        except urllib.error.HTTPError as err:
            raise RuntimeError(err.read().decode(errors="replace").strip())


def _template(program, msg):
    pat = msg
    for rx, rep in _MASK:
        pat = rx.sub(rep, pat)
    pat = re.sub(r"\s+", " ", pat).strip()
    return f"{program}: {pat}"[:300]


def load(run_dir, now, device_ok, extra=()):
    """Load the run's syslog (up to `now`, devices passing device_ok) into its own
    database unless already there. The agent's queries run inside that database,
    where the tables carry the production names."""
    import hashlib
    sig = hashlib.blake2b("".join(f"{r['ts']:.3f}{r['node']}{r['msg']}" for r in extra).encode(), digest_size=6).hexdigest()
    db = "r_" + hashlib.blake2b(f"{os.path.abspath(run_dir)}@{now:.0f}+{sig}".encode(), digest_size=6).hexdigest()
    admin = ClickHouse()
    ch = ClickHouse(db)
    try:
        if admin.q(f"SELECT count() FROM {db}.netsim_loaded").strip() == "1":
            return ch
    except RuntimeError:
        pass
    admin.q(f"DROP DATABASE IF EXISTS {db}")
    admin.q(f"CREATE DATABASE {db}")
    ch.q("""CREATE TABLE la_logs (log_id UUID DEFAULT generateUUIDv7(), event_type_id UUID,
            network_name LowCardinality(String), device LowCardinality(String),
            timestamp DateTime64(3, 'UTC'), message String, field_values Array(String),
            fields Map(String, String)) ENGINE = MergeTree ORDER BY (device, timestamp)""")
    ch.q("""CREATE TABLE la_event_types (event_type_id UUID, label String, pattern String,
            field_labels Array(String)) ENGINE = MergeTree ORDER BY event_type_id""")
    ch.q("""CREATE TABLE la_logs_hourly (bucket DateTime('UTC'), network_name LowCardinality(String),
            event_type_id UUID, device LowCardinality(String), logs_count UInt64)
            ENGINE = SummingMergeTree ORDER BY (bucket, device, event_type_id)""")
    types, rows = {}, []
    with open(f"{run_dir}/telemetry/syslog.jsonl") as f:
        recs = [r for r in (json.loads(line) for line in f) if r["ts"] <= now and device_ok(r["node"])]
    recs = sorted(recs + [r for r in extra if r["ts"] <= now], key=lambda r: r["ts"])   # extra: derived records
    if True:
        for r in recs:
            pat = _template(r["program"], r["msg"])
            et = types.setdefault(pat, str(uuid.uuid5(uuid.NAMESPACE_URL, pat)))
            fields = {"program": r["program"], "severity": str(r["severity"])}
            ips, ifs = _IP.findall(r["msg"]), _IF.findall(r["msg"])
            if ips:
                fields["ip"] = ips[0]
            if ifs:
                fields["interface"] = ifs[0]
            ts = __import__("datetime").datetime.fromtimestamp(r["ts"], __import__("datetime").timezone.utc)
            stamp = ts.strftime("%Y-%m-%d %H:%M:%S.") + f"{ts.microsecond // 1000:03d}"
            rows.append({"event_type_id": et, "network_name": NETWORK, "device": r["node"], "timestamp": stamp,
                         "message": f"{ts.strftime('%Y-%m-%dT%H:%M:%S.')}{ts.microsecond // 1000:03d}Z {r['node']} "
                                    f"{r['program']}{'[' + str(r['pid']) + ']' if r.get('pid') else ''}: {r['msg']}",
                         "field_values": list(fields.values()), "fields": fields})
    if rows:
        ch.q("INSERT INTO la_logs (event_type_id, network_name, device, timestamp, message, field_values, fields) "
             "FORMAT JSONEachRow", data="\n".join(json.dumps(r) for r in rows).encode())
    ets = [{"event_type_id": et, "label": " ".join(pat.replace("<n>", "").replace("<ip>", "").split()[:8])[:80],
            "pattern": pat, "field_labels": ["program", "severity", "ip", "interface"]} for pat, et in types.items()]
    if ets:
        ch.q("INSERT INTO la_event_types FORMAT JSONEachRow",
             data="\n".join(json.dumps(r) for r in ets).encode())
    ch.q("""INSERT INTO la_logs_hourly SELECT toStartOfHour(timestamp), network_name, event_type_id, device,
            count() FROM la_logs GROUP BY 1, 2, 3, 4""")
    ch.q("CREATE TABLE netsim_loaded (run String) ENGINE = TinyLog")
    ch.q("INSERT INTO netsim_loaded VALUES ('loaded')")
    return ch


def execute(ch, command):
    """Run one read-only statement the way the production tool does."""
    sql = command.strip().rstrip(";")
    if not re.match(r"(?is)^\s*(select|with|show|describe|desc|explain)\b", sql):
        return {"error": "The execution failed: Each statement needs at least one SELECT component. | sql: " + sql[:200]}
    if re.search(r"(?i)\bsystem\.|netsim_loaded", sql):
        return {"error": "The execution failed: Table is not accessible through this server. | sql: " + sql[:200]}
    sql = re.sub(r"(?i)\bdefault\.(la_\w+)", r"\1", sql)      # the production database name maps to this run's
    try:
        raw = ch.q(sql, readonly=True, fmt="JSONCompact")
    except RuntimeError as e:
        return {"error": "The execution failed: " + str(e)[:600]}
    try:
        res = json.loads(raw)
    except ValueError:
        return {"text": raw[:4000]}
    data = res.get("data", [])
    if len(data) > MAX_ROWS:
        return {"message": "This query returned too many rows. Please adjust the query to get a smaller result set."}
    return {"columns": [c["name"] for c in res.get("meta", [])], "data": data}


TABLE_INFO = {
    "default.la_logs": "one row per log message: log_id UUID, event_type_id UUID, network_name, device, "
                       "timestamp DateTime64(3,'UTC') (event time), message String, field_values Array(String), "
                       "fields Map(String,String) (program, severity, ip, interface when present)",
    "default.la_event_types": "mined message templates: event_type_id UUID, label String, pattern String, "
                              "field_labels Array(String)",
    "default.la_logs_hourly": "hourly counts: bucket DateTime('UTC'), network_name, event_type_id UUID, device, "
                              "logs_count UInt64",
}
