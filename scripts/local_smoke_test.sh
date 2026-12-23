#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Replace Bash so the Python runner receives signals and owns both server trees.
exec python scripts/local_smoke.py "$@"
