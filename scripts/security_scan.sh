#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
export PATH="$PWD/build/security-tools/Scripts:$PWD/build/security-tools/bin:$PATH"
export SEMGREP_SEND_METRICS=off SEMGREP_ENABLE_VERSION_CHECK=0 PYTHONUTF8=1
bandit -r src -f json -o build/bandit-report.json --exit-zero
semgrep scan --metrics=off --disable-version-check --config scripts/security-rules.yml --strict --json-output build/semgrep-report.json src frontend/src
python - <<'PY'
import json
from pathlib import Path

for name in ("bandit", "semgrep"):
    report = json.loads(Path(f"build/{name}-report.json").read_text(encoding="utf8"))
    if report["errors"]:
        raise SystemExit(f"{name} reported scan errors")
    findings = report["results"]
    print(f"{name}: {len(findings)} findings")
    for finding in findings:
        severity = finding["issue_severity"] if name == "bandit" else finding["extra"]["severity"]
        if severity.upper() in {"ERROR", "HIGH", "CRITICAL"}:
            raise SystemExit(f"Blocking {severity} finding in {name}")
PY
