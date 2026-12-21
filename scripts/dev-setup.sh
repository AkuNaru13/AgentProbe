#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if ! docker ps >/dev/null 2>&1; then
  echo "Docker is unavailable. Install Docker or start the daemon." >&2
  exit 1
fi

docker compose build
docker compose up -d --remove-orphans

cat <<'COMMANDS'
API docs: http://localhost:8000/docs
Dashboard: http://localhost:5173 (first startup installs npm packages)
Follow startup: docker compose logs -f
Local checks: make test, make lint, make audit
Stop and keep data: make down
COMMANDS
