from .assertions import equal
from .models import redact_secrets


def replay_trace(trace: dict) -> list[dict]:
    return redact_secrets(trace)["steps"]


def compare_with_baseline(current: dict, baseline: dict) -> dict:
    def index(t):
        steps = replay_trace(t)
        items = {s["id"]: s for s in steps}
        if len(items) != len(steps):
            raise ValueError("Duplicate step")
        return items

    a, b = index(current), index(baseline)
    added = [a[k] for k in a if k not in b]
    removed = [b[k] for k in b if k not in a]
    changed = [
        {"id": k, "current": a[k], "baseline": b[k]}
        for k in a
        if k in b and not equal(a[k], b[k])
    ]
    if [k for k in a if k in b] != [k for k in b if k in a]:
        changed.append({"field": "order", "current": list(a), "baseline": list(b)})
    if not equal(current.get("final_response"), baseline.get("final_response")):
        changed.append({"field": "final_response"})
    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "verdict": "fail" if added or removed or changed else "pass",
    }
