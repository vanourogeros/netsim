#!/usr/bin/env bash
# Run a stock NetBox next to the lab (postgres + redis + netbox), reachable only
# on 127.0.0.1:8085. Credentials are generated once into .netbox.env (git-ignored).
#   scripts/netbox-up.sh          start (or reuse) the instance
#   scripts/netbox-up.sh reset    destroy it and its data, then start fresh
set -euo pipefail
cd "$(dirname "$0")/.."
D="sudo -n docker"
if [ "${1:-}" = "reset" ]; then
  $D rm -f netsim-netbox netsim-netbox-pg netsim-netbox-redis >/dev/null 2>&1 || true
  $D volume rm netsim-netbox-pg >/dev/null 2>&1 || true
fi
if [ ! -f .netbox.env ]; then
  umask 077
  { echo "NB_DB_PASSWORD=$(openssl rand -hex 16)"; echo "NB_SECRET_KEY=$(openssl rand -hex 32)";
    echo "NB_ADMIN_PASSWORD=$(openssl rand -hex 12)"; echo "NB_URL=http://127.0.0.1:8085"; } > .netbox.env
fi
. ./.netbox.env
$D network inspect netsim-netbox >/dev/null 2>&1 || $D network create netsim-netbox >/dev/null
run() { name=$1; shift; $D container inspect "$name" >/dev/null 2>&1 || $D run -d --name "$name" --network netsim-netbox --restart unless-stopped "$@" >/dev/null || { echo "failed to create $name" >&2; exit 1; }; $D start "$name" >/dev/null; }
run netsim-netbox-pg -v netsim-netbox-pg:/var/lib/postgresql/data \
    -e POSTGRES_DB=netbox -e POSTGRES_USER=netbox -e POSTGRES_PASSWORD="$NB_DB_PASSWORD" postgres:16-alpine
run netsim-netbox-redis redis:7-alpine
run netsim-netbox -p 127.0.0.1:8085:8080 \
    -e DB_HOST=netsim-netbox-pg -e DB_NAME=netbox -e DB_USER=netbox -e DB_PASSWORD="$NB_DB_PASSWORD" \
    -e REDIS_HOST=netsim-netbox-redis -e REDIS_CACHE_HOST=netsim-netbox-redis -e REDIS_DATABASE=0 -e REDIS_CACHE_DATABASE=1 \
    -e SECRET_KEY="$NB_SECRET_KEY" -e SKIP_SUPERUSER=false -e SUPERUSER_NAME=admin \
    -e SUPERUSER_EMAIL=admin@example.invalid -e SUPERUSER_PASSWORD="$NB_ADMIN_PASSWORD" \
    -e ALLOWED_HOSTS='*' -e GRAPHQL_ENABLED=true netboxcommunity/netbox:v4.2
echo -n "waiting for NetBox "
for i in $(seq 180); do
  if curl -fsS -o /dev/null "$NB_URL/api/status/" 2>/dev/null || [ "$(curl -s -o /dev/null -w '%{http_code}' "$NB_URL/api/status/")" = "403" ]; then echo " up"; exit 0; fi
  echo -n "."; sleep 5
done
echo " timed out"; $D logs --tail 20 netsim-netbox; exit 1
