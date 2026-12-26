import json
import re

from .models import redact_secrets
from .replay import compare_with_baseline
from .storage import DATA

BASE = DATA / "baselines"


def path(key):
    if not re.fullmatch("[a-zA-Z0-9_-]{1,100}", key):
        raise ValueError("Invalid baseline ID")
    p = BASE / (key + ".json")
    if BASE.is_symlink() or p.is_symlink():
        raise ValueError("Unsafe path")
    return p


def create_baseline(trace: dict) -> str:
    key = trace["id"]
    target = path(key)
    payload = json.dumps(redact_secrets(trace), indent=2)
    BASE.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf8") as f:
        f.write(payload)
    return key


def run_regression(scenario_id: str, current: dict) -> dict:
    return compare_with_baseline(
        current, json.loads(path(scenario_id).read_text(encoding="utf8"))
    )
