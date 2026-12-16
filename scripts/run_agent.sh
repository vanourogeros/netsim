#!/usr/bin/env bash
# Run a headless Claude Code agent on one finished run, with only the incident
# tools (MCP server netops), then grade its diagnosis.
#
#   scripts/run_agent.sh RUN_DIR [MODEL] [SESSION]
#   PLAYBOOK=data/otto/10_wan_ticket_analysis_2.md scripts/run_agent.sh ...   # append a playbook
#   PROFILE=otto,no_cli scripts/run_agent.sh ...    # tool profile (see netsim/agent/tools.py)
#   TICKET=vague scripts/run_agent.sh ...           # ticket variant from the scenario
#   LIE="aaa-1:ospf_neighbor+route_total:35" ...    # stale metrics on a node from 35 s on
#   MAXCALLS=15 ...                                 # tool-call budget (the agent is told)
#   INCIDENT=2 ...                                  # which incident of a multi-incident run
#
# The agent runs from an empty directory so no project file (CLAUDE.md, ground
# truth) is in its context. Its transcript, tool calls, diagnosis and grade go
# to RUN_DIR/agent/<SESSION>/.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
RUN=$(cd "$1" && pwd)
MODEL=${2:-sonnet}
SESSION=${3:-$MODEL-$(date -u +%Y%m%dT%H%M%SZ)}
OUT="$RUN/agent/$SESSION"
mkdir -p "$OUT"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

cat > "$WORK/mcp.json" <<JSON
{"mcpServers": {"netops": {"type": "stdio", "command": "python3",
  "args": ["-m", "netsim.agent.mcp_server", "$RUN", "--session", "$SESSION", "--profile", "${PROFILE:-}", "--ticket", "${TICKET:-}", "--lie", "${LIE:-}", "--max-calls", "${MAXCALLS:-0}", "--incident", "${INCIDENT:-}"],
  "env": {"PYTHONPATH": "$ROOT"}}}}
JSON

SYSTEM="You are a network operations engineer at a managed SD-WAN / network service provider.
You investigate one customer ticket using only the netops tools (inventory, intended configuration,
telemetry and, where available, read-only commands on the routers). You cannot change anything.
The clock is frozen at the moment you picked up the ticket; telemetry exists up to then.
Work out what is wrong, where, and whether the problem is still ongoing. When done, call
submit_diagnosis exactly once, then give a short written answer for the engineer on duty."
if [ "${MAXCALLS:-0}" != "0" ]; then
  SYSTEM="$SYSTEM
You have a budget of ${MAXCALLS} tool calls for the investigation; after that only submit_diagnosis works."
fi
if [ -n "${PLAYBOOK:-}" ]; then
  SYSTEM="$SYSTEM

$(cat "$ROOT/$PLAYBOOK")"
fi

cd "$WORK"
claude -p "A new ticket was assigned to you. Start with get_ticket." \
  --model "$MODEL" \
  --system-prompt "$SYSTEM" \
  --tools "" \
  --mcp-config "$WORK/mcp.json" --strict-mcp-config \
  --allowedTools "mcp__netops" \
  --output-format stream-json --verbose \
  --no-session-persistence \
  > "$OUT/transcript.jsonl" 2> "$OUT/stderr.log" || echo "agent exited with $?" >&2

python3 - "$OUT/transcript.jsonl" > "$OUT/final_answer.md" <<'PY'
import json, sys
last = ""
for line in open(sys.argv[1]):
    try:
        m = json.loads(line)
    except ValueError:
        continue
    if m.get("type") == "result":
        last = m.get("result") or last
        print(f"<!-- cost_usd={m.get('total_cost_usd')} turns={m.get('num_turns')} duration_ms={m.get('duration_ms')} -->")
print(last)
PY
cd "$ROOT"
if [[ ",${PROFILE:-}," == *,prod,* || ",${PROFILE:-}," == *,freeform,* || ",${PROFILE:-}," == *,discovery,* ]]; then
  python3 -m netsim.agent.judge "$RUN" "$SESSION" ${RUBRIC:+--rubric "$RUBRIC"}
else
  python3 -m netsim.agent.grade "$RUN" "$SESSION"
fi
