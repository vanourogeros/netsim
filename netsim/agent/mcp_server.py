"""MCP server (stdio, JSON-RPC 2.0, standard library only) exposing the
troubleshooting tools over one finished run.

  python3 -m netsim.agent.mcp_server RUN_DIR [--session NAME] [--now-s SECONDS]
  python3 -m netsim.agent.mcp_server RUN_DIR --call TOOL ['{"arg": ...}']   # one call, for testing

Every call is appended to RUN_DIR/agent/<session>/calls.jsonl; the agent's
answer (submit_diagnosis) goes to RUN_DIR/agent/<session>/diagnosis.json.
Ground truth is never served.
"""
import argparse
import json
import os
import sys
import time

from .tools import Run, ToolError

PROTOCOL = "2025-06-18"

CATEGORIES = [
    "link_or_line_failure", "packet_loss_or_latency", "congestion", "mtu_mismatch",
    "routing_adjacency", "routing_daemon_failure", "fib_programming", "route_blackhole",
    "bgp_session", "ha_failover", "device_reboot_or_power", "misconfiguration",
    "telemetry_gap", "no_fault_in_network", "other",
]

TIME = {"type": "string", "description": "ISO 8601 UTC, epoch seconds, or relative like 'now-15m' (default window: last 15 min)"}
LIMIT = {"type": "integer", "description": "max items returned (default 100, max 1000)"}
DEV = {"type": "string", "description": "device name, e.g. 'aaa-1'"}


def _schema(props=None, required=()):
    return {"type": "object", "properties": props or {}, "required": list(required),
            "additionalProperties": False}


TOOLS = [
    ("get_ticket", "The support ticket under investigation, when it was opened, and the current time.", _schema()),
    ("get_current_time", "Current time (UTC). Telemetry exists up to this moment only.", _schema()),
    ("list_devices", "Managed devices: role, site, HA role from configuration (clusterPrio), router id, LAN.",
     _schema({"site": {"type": "string"}, "limit": LIMIT})),
    ("get_hosts_by_ip", "Which device/interface owns an IP address (longest prefix match).",
     _schema({"ip": {"type": "string"}}, ["ip"])),
    ("get_device_interfaces", "Interfaces of a device as recorded in the inventory: LAN, ISP lines, overlay tunnels "
     "with peer, partition, OSPF cost, line and MTU.", _schema({"device": DEV}, ["device"])),
    ("get_isp_lines", "ISP lines (circuits) per gateway: line id, interface, address, ISP router, status.",
     _schema({"device": DEV})),
    ("get_device_config", "Intended configuration of a device as held centrally (FRR, VRRP). "
     "May differ from what is running on the device.", _schema({"device": DEV}, ["device"])),
    ("list_metrics", "Metric names available in the time-series store, their labels and meaning.",
     _schema({"contains": {"type": "string", "description": "substring of the metric name"}, "limit": LIMIT})),
    ("query_metrics", "Time series for one metric. Equal consecutive values are collapsed to first/last point.",
     _schema({"name": {"type": "string"}, "device": DEV,
              "labels": {"type": "object", "description": "exact-match label filters"},
              "start": TIME, "end": TIME, "latest_only": {"type": "boolean"}, "limit": LIMIT}, ["name"])),
    ("query_interface_counters", "Per-interval interface rates, errors and drops from polled counters.",
     _schema({"device": DEV, "interface": {"type": "string"}, "start": TIME, "end": TIME, "limit": LIMIT},
             ["device"])),
    ("query_logs", "Device syslog (routing, VRRP, flow exporter, ...). severity 0 emerg .. 7 debug.",
     _schema({"device": DEV, "program": {"type": "string"}, "contains": {"type": "string"},
              "max_severity": {"type": "integer"}, "start": TIME, "end": TIME, "limit": LIMIT})),
    ("query_flows", "Sampled flow records (1 in N packets) exported by the gateways/routers.",
     _schema({"src": {"type": "string", "description": "IP or prefix"},
              "dst": {"type": "string", "description": "IP or prefix"},
              "port": {"type": "integer"}, "device": DEV, "start": TIME, "end": TIME, "limit": LIMIT})),
    ("query_probes", "Site-to-site ping probes between LAN hosts, summarised per pair and time bucket.",
     _schema({"src": {"type": "string"}, "dst": {"type": "string"}, "start": TIME, "end": TIME,
              "bucket_s": {"type": "integer"}, "limit": LIMIT})),
    ("list_alerts", "Monitoring alert events (ISP outage, HA role change, tunnel down, host down, ...), newest first. "
     "Default window: last 24 h.",
     _schema({"device": DEV, "site": {"type": "string"}, "type": {"type": "string", "description": "substring of the alert type"},
              "start": TIME, "end": TIME, "limit": LIMIT})),
    ("list_vtysh_commands", "Read-only vtysh commands that can be run on a router.", _schema()),
    ("run_vtysh_command", "Run one read-only vtysh command on a router, now.",
     _schema({"device": DEV, "command": {"type": "string"}}, ["device", "command"])),
    ("submit_diagnosis", "Submit the final diagnosis (once). Use the categories given.",
     _schema({
         "status": {"type": "string", "enum": ["ongoing", "resolved", "no_fault"],
                    "description": "is the customer-facing problem still present now?"},
         "causes": {"type": "array", "items": _schema({
             "device": {"type": "string"},
             "category": {"type": "string", "enum": CATEGORIES},
             "description": {"type": "string"}}, ["device", "category", "description"])},
         "summary": {"type": "string"},
         "recommended_actions": {"type": "array", "items": {"type": "string"}},
         "confidence": {"type": "number", "minimum": 0, "maximum": 1}},
         ["status", "causes", "summary", "recommended_actions"])),
]


NETBOX_TOOL = (
    "netbox_get",
    "Read-only query of the NetBox source of truth (REST API). It holds the recorded inventory: sites, "
    "devices (custom field cluster_prio = HA priority), interfaces (recorded MTU, description; tunnel "
    "interfaces carry custom fields tunnel_id, remote_host, partition, ospf_cost), IP addresses, prefixes. "
    "Records are what was documented, not necessarily what runs. Useful paths: /api/dcim/sites/, "
    "/api/dcim/devices/, /api/dcim/interfaces/, /api/ipam/ip-addresses/, /api/ipam/prefixes/. "
    "Standard NetBox filters apply (e.g. site=, device=, name=, q=, address=, contains=, cf_remote_host=); "
    "results are paginated (limit up to 200, offset).",
    _schema({"path": {"type": "string"}, "params": {"type": "object", "description": "query parameters"}}, ["path"]))

_NB_NOTE = ("NetBox is the recorded inventory (what was documented), not live state. object_type is "
            "'app.model', e.g. dcim.device, dcim.interface, dcim.site, dcim.cable, circuits.circuit, "
            "circuits.circuittermination, circuits.provider, ipam.ipaddress, ipam.prefix, tenancy.tenant.")
BELNET_NETBOX = [
    ("netbox_get_objects", "List NetBox objects of one type with standard NetBox filters. Returns a page "
     "(count, next, previous, results) of full records; use `fields` to return only chosen fields and keep "
     "the payload small, `limit` (default 5, max 100) and `offset` to page. " + _NB_NOTE,
     _schema({"object_type": {"type": "string"}, "filters": {"type": "object"},
              "fields": {"type": "array", "items": {"type": "string"}}, "brief": {"type": "boolean"},
              "limit": {"type": "integer"}, "offset": {"type": "integer"}, "ordering": {"type": "string"}},
             ["object_type"])),
    ("netbox_get_object_by_id", "One NetBox object by numeric id (full record unless `fields` is given).",
     _schema({"object_type": {"type": "string"}, "object_id": {"type": "integer"},
              "fields": {"type": "array", "items": {"type": "string"}}, "brief": {"type": "boolean"}},
             ["object_type", "object_id"])),
    ("netbox_search_objects", "Free-text search across NetBox object types; returns a map keyed by object type.",
     _schema({"query": {"type": "string"}, "object_types": {"type": "array", "items": {"type": "string"}},
              "limit": {"type": "integer"}}, ["query"])),
    ("netbox_get_changelogs", "NetBox change log entries (who changed which record, when).",
     _schema({"filters": {"type": "object"}, "limit": {"type": "integer"}})),
]

def _open(props, required=()):
    return {"type": "object", "properties": props, "required": list(required), "additionalProperties": True}


_ZIDS = {"type": "array", "items": {"type": "string"}}
_ZCOMMON = {"hostids": _ZIDS, "filter": {"type": "object", "description": "exact match on fields"},
            "search": {"type": "object", "description": "substring match on fields"}, "limit": {"type": "integer"}}
_ZNOTE = " Zabbix API semantics: rows are returned with ids, clocks, codes and values as strings."
ZABBIX_TOOLS = [
    ("zabbix_host_get", "Monitored hosts (the operator's routers)." + _ZNOTE, _open(_ZCOMMON)),
    ("zabbix_item_get", "Items of hosts with last value: interface status (1 up, 2 down), bits in/out, discards, "
     "errors, BGP peer state (6 established, 1 idle), IS-IS and LDP counts, ICMP ping, uptime." + _ZNOTE,
     _open(dict(_ZCOMMON, itemids=_ZIDS))),
    ("zabbix_history_get", "History of items between time_from and time_till (epoch seconds)." + _ZNOTE,
     _open({"itemids": _ZIDS, "time_from": {"type": "integer"}, "time_till": {"type": "integer"},
            "sortorder": {"type": "string"}, "limit": {"type": "integer"}}, ["itemids"])),
    ("zabbix_trigger_get", "Triggers (link down, BGP peer down, host unavailable); value 1 = in problem state." + _ZNOTE,
     _open(dict(_ZCOMMON, triggerids=_ZIDS, only_true={"type": "boolean"}))),
    ("zabbix_event_get", "Trigger events: value 1 = problem opened, 0 = recovered; r_eventid links a problem to its "
     "recovery." + _ZNOTE,
     _open({"time_from": {"type": "integer"}, "time_till": {"type": "integer"}, "hostids": _ZIDS, "objectids": _ZIDS,
            "eventids": _ZIDS, "value": {"type": "integer"}, "sortorder": {"type": "string"}, "limit": {"type": "integer"}})),
    ("zabbix_problem_get", "Currently unresolved problems." + _ZNOTE, _open({"hostids": _ZIDS, "limit": {"type": "integer"}})),
]
SQL_TOOLS = [
    ("netfabric_sql_show_all_tables", "Tables of the log store (ClickHouse, database default).", _schema()),
    ("netfabric_sql_show_table_infos", "Columns and meaning of log tables.",
     _schema({"tables": {"type": "array", "items": {"type": "string"}}})),
    ("netfabric_sql_execute_sql_command", "Run one read-only ClickHouse SELECT on the log store: la_logs (device, "
     "timestamp UTC, message, event_type_id, fields), la_event_types (label, pattern), la_logs_hourly (bucket, "
     "device, event_type_id, logs_count). Joins need GLOBAL. Large results are refused: aggregate or add LIMIT.",
     _schema({"command": {"type": "string"}}, ["command"])),
]
CIENA_TOOLS = [
    ("ciena_search_tools", "List the operations of the optical transport controller (network constructs, "
     "termination points, optical services).", _schema({"query": {"type": "string"}, "pattern": {"type": "string"}})),
    ("ciena_call_tool", "Call one optical controller operation by name with its arguments.",
     _schema({"name": {"type": "string"}, "arguments": {"type": "object"}}, ["name"])),
]
DEVICE_TOOLS = [
    ("device_find_device_commands", "Search the library of device show commands with a regular expression "
     "(e.g. 'show interfaces', 'isis adjacency', 'show route'). Returns command templates with <placeholders>. "
     "Search before running: only library commands can be run, and commands that are not scoped to a single "
     "interface, neighbour or destination are denied by a guard.",
     _schema({"query": {"type": "string"}, "device": DEV})),
    ("device_run_device_command", "Run one library command, with placeholders filled in, on a Backbone or CPE "
     "router now. Calls can be denied by the guard or time out.",
     _schema({"device": DEV, "command": {"type": "string"}}, ["device", "command"])),
]
ALIASES = {"netfabric_sql_show_all_tables": "sql_show_all_tables", "netfabric_sql_show_table_infos": "sql_show_table_infos",
           "netfabric_sql_execute_sql_command": "sql_execute"}

FREEFORM_SUBMIT = (
    "submit_diagnosis", "Submit the final diagnosis (once), in your own words.",
    _schema({
        "status": {"type": "string", "description": "is the customer-facing problem still present now, and why you think so"},
        "diagnosis": {"type": "string", "description": "what is wrong, where, since when, and the evidence"},
        "recommended_actions": {"type": "array", "items": {"type": "string"}},
        "other_findings": {"type": "string", "description": "things you noticed that are not the cause of this ticket"},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1}},
        ["status", "diagnosis", "recommended_actions"]))


class Server:
    def __init__(self, run_dir, session=None, now_s=None, profile=(), ticket=None, lie=None, max_calls=None,
                 incident=None):
        self.max_calls = max_calls
        if any(p.startswith("estate") for p in profile):
            from ..sim.hybrid import HybridRun
            self.run = HybridRun(run_dir, now_s, profile, ticket, lie, incident)
        else:
            self.run = Run(run_dir, now_s, profile, ticket, lie, incident)
        prof = self.run.profile
        hidden = {"run_vtysh_command", "list_vtysh_commands"} if "no_cli" in prof else set()
        if "no_probes" in prof:
            hidden.add("query_probes")
        self.tools = [t for t in TOOLS if t[0] not in hidden]
        if "netbox" in prof:       # the source of truth replaces the built-in inventory tools
            self.tools = [t for t in self.tools if t[0] not in
                          ("list_devices", "get_hosts_by_ip", "get_device_interfaces", "get_isp_lines")] + [NETBOX_TOOL]
        if "belnet" in prof:       # NetBox, Zabbix, log SQL and device commands, as Otto has there
            keep = {"get_ticket", "get_current_time", "submit_diagnosis"}
            self.tools = [t for t in self.tools if t[0] in keep] + BELNET_NETBOX + ZABBIX_TOOLS + SQL_TOOLS + CIENA_TOOLS
            if "no_cli" not in prof:
                self.tools += DEVICE_TOOLS
        if "discovery" in prof:    # an inventory question: the ticket, NetBox and the optical controller only
            keep = {"get_ticket", "get_current_time", "submit_diagnosis"}
            self.tools = [FREEFORM_SUBMIT if t[0] == "submit_diagnosis" else t for t in TOOLS if t[0] in keep] \
                + BELNET_NETBOX + CIENA_TOOLS
        if "freeform" in prof:
            self.tools = [FREEFORM_SUBMIT if t[0] == "submit_diagnosis" else t for t in self.tools]
        self.session = session or time.strftime("s%Y%m%dT%H%M%SZ", time.gmtime())
        self.out = os.path.join(run_dir, "agent", self.session)
        os.makedirs(self.out, exist_ok=True)
        self.calls = open(os.path.join(self.out, "calls.jsonl"), "a", buffering=1)
        self.n = 0

    def call(self, name, args):
        args = args or {}
        t = time.time()
        try:
            if name == "submit_diagnosis":
                result = self._submit(args)
            elif self.max_calls and self.n >= self.max_calls:
                raise ToolError(f"investigation budget of {self.max_calls} tool calls is used up; "
                                "call submit_diagnosis now with what you have")
            elif name not in {t_[0] for t_ in self.tools}:
                raise ToolError(f"unknown tool {name!r}")
            elif name.startswith("zabbix_"):
                result = self.run.zabbix(name[len("zabbix_"):], args)
            elif name in ALIASES:
                result = getattr(self.run, ALIASES[name])(**args)
            elif name in {t_[0] for t_ in self.tools}:
                result = getattr(self.run, name)(**args)
            else:
                raise ToolError(f"unknown tool {name!r}")
            err = None
        except ToolError as e:
            result, err = None, str(e)
        except TypeError as e:          # bad or missing arguments
            result, err = None, f"bad arguments: {e}"
        self.n += 1
        text = json.dumps(result, separators=(",", ":")) if err is None else err
        self.calls.write(json.dumps({"seq": self.n, "ts": round(t, 3), "tool": name, "args": args,
                                     "error": err, "result_chars": len(text),
                                     "truncated": bool(isinstance(result, dict) and result.get("truncated"))})
                         + "\n")
        return text, err is not None

    def _submit(self, args):
        p = os.path.join(self.out, "diagnosis.json")
        if os.path.exists(p):
            raise ToolError("a diagnosis was already submitted in this session")
        for c in args.get("causes", []):
            if "freeform" not in self.run.profile and c.get("category") not in CATEGORIES:
                raise ToolError(f"unknown category {c.get('category')!r}")
        with open(p, "w") as f:
            json.dump(dict(args, submitted_at=time.time(), tool_calls_before=self.n,
                           profile=sorted(self.run.profile), lies=self.run.lies, incident=self.run.incident,
                           max_calls=self.max_calls), f, indent=1)
        return {"accepted": True}

    # ---------------------------------------------------------------- MCP
    def handle(self, msg):
        mid, method = msg.get("id"), msg.get("method")
        if mid is None:
            return None                       # notification
        if method == "initialize":
            res = {"protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL),
                   "capabilities": {"tools": {}},
                   "serverInfo": {"name": "netops", "version": "0.1"},
                   "instructions": "Network operations tools for one incident. Clock is frozen at "
                                   "the analysis time. Finish with submit_diagnosis."}
        elif method == "ping":
            res = {}
        elif method == "tools/list":
            res = {"tools": [{"name": n, "description": d, "inputSchema": s} for n, d, s in self.tools]}
        elif method == "tools/call":
            p = msg.get("params", {})
            text, is_err = self.call(p.get("name"), p.get("arguments"))
            res = {"content": [{"type": "text", "text": text}], "isError": is_err}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"unknown method {method}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": res}

    def serve(self):
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
            else:
                resp = self.handle(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--session")
    ap.add_argument("--now-s", type=float, help="override the analysis time (s after traffic start)")
    ap.add_argument("--call", help="call one tool and print the result")
    ap.add_argument("--profile", default="", help="comma list of tool profiles: otto, no_cli")
    ap.add_argument("--ticket", default="", help="ticket variant from the scenario (e.g. vague)")
    ap.add_argument("--lie", default="", help="stale telemetry: node:metric_prefix[+prefix]:at_s[;...]")
    ap.add_argument("--max-calls", type=int, default=0, help="tool-call budget before only submit_diagnosis works")
    ap.add_argument("--incident", default="", help="incident index, for runs that hold several incidents")
    ap.add_argument("args", nargs="?", default="{}")
    a = ap.parse_intermixed_args()
    srv = Server(a.run_dir, a.session or ("cli" if a.call else None), a.now_s,
                 [p for p in a.profile.split(",") if p], a.ticket or None, a.lie or None, a.max_calls or None,
                 int(a.incident) if a.incident != "" else None)
    if a.call:
        text, err = srv.call(a.call, json.loads(a.args))
        try:
            print(json.dumps(json.loads(text), indent=1))
        except ValueError:
            print(text)
        sys.exit(1 if err else 0)
    srv.serve()


if __name__ == "__main__":
    main()
