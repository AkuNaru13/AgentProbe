#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python -m pip install coverage coverage-badge
python -m coverage run --source=src -m pytest -q
python -m coverage report
python -m coverage html
if python -c 'import coverage_badge.__main__' 2>/dev/null; then
  coverage-badge -o coverage-badge.svg -r
else
  # Older coverage-badge versions require the removed pkg_resources module.
  python - <<'PY'
from pathlib import Path
from coverage import Coverage
import io

cov = Coverage()
cov.load()
percent = cov.report(file=io.StringIO())
Path("coverage-badge.svg").write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="124" height="22">
<rect width="124" height="22" rx="4" fill="#164e63"/>
<text x="62" y="15" text-anchor="middle" fill="white" font-family="sans-serif" font-size="12">coverage {percent:.0f}%</text>
</svg>""", encoding="utf-8")
PY
fi
