#!/usr/bin/env bash
# Run a stock ClickHouse next to the lab for the log store (127.0.0.1:8123 only).
#   scripts/clickhouse-up.sh [reset]
set -euo pipefail
cd "$(dirname "$0")/.."
D="sudo -n docker"
[ "${1:-}" = "reset" ] && { $D rm -f netsim-clickhouse >/dev/null 2>&1 || true; }
if [ ! -f .clickhouse.env ]; then
  umask 077
  { echo "CH_PASSWORD=$(openssl rand -hex 12)"; echo "CH_URL=http://127.0.0.1:8123"; } > .clickhouse.env
fi
. ./.clickhouse.env
$D container inspect netsim-clickhouse >/dev/null 2>&1 || $D run -d --name netsim-clickhouse --restart unless-stopped \
  -p 127.0.0.1:8123:8123 --ulimit nofile=262144:262144 \
  -e CLICKHOUSE_USER=netsim -e CLICKHOUSE_PASSWORD="$CH_PASSWORD" -e CLICKHOUSE_DEFAULT_ACCESS_MANAGEMENT=1 \
  clickhouse/clickhouse-server:24.8 >/dev/null
$D start netsim-clickhouse >/dev/null
echo -n "waiting for ClickHouse "
for i in $(seq 60); do
  if [ "$(curl -s "$CH_URL/ping" 2>/dev/null)" = "Ok." ]; then echo " up"; exit 0; fi
  echo -n "."; sleep 2
done
echo " timed out"; exit 1
