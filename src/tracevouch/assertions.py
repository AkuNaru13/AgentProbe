import regex

from .models import MASK, redact_secrets

ABSENT = object()


def lookup(value, path):
    for key in path.replace("[", ".").replace("]", "").split("."):
        if isinstance(value, dict):
            value = value.get(key, ABSENT)
        elif isinstance(value, list):
            if key.isdecimal() and len(key) < 10:
                value = value[int(key)] if int(key) < len(value) else ABSENT
            else:
                value = next(
                    (v for v in value if isinstance(v, dict) and v.get("id") == key),
                    ABSENT,
                )
        else:
            return ABSENT
        if value == MASK:
            return MASK
    return value


def equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b


def check(op, a, b):
    if a == MASK:
        return None
    if op == "missing":
        return a is ABSENT
    if a is ABSENT or b is ABSENT:
        return None
    if op == "eq":
        return equal(a, b)
    if op == "neq":
        return not equal(a, b)
    if op in ("gt", "lt") and type(a) in (int, float) and type(b) in (int, float):
        return a > b if op == "gt" else a < b
    if op == "contains":
        if isinstance(a, list):
            return any(equal(x, b) for x in a)
        if isinstance(a, (dict, str)) and isinstance(b, str):
            return b in a
    if op == "regex" and isinstance(a, str) and isinstance(b, str) and len(b) <= 256:
        try:
            return bool(regex.search(b, a, timeout=0.05))
        except (regex.error, TimeoutError, OverflowError, RecursionError):
            return None
    return None


def evaluate(trace: dict, rules: list[dict]) -> dict:
    trace = redact_secrets(trace)
    results = []
    for rule in redact_secrets(rules):
        op = rule.get("op", rule.get("operator"))
        path = rule.get("path", rule.get("field"))
        source = trace
        if "step_id" in rule:
            source = next(
                (
                    step
                    for step in trace.get("steps", [])
                    if step.get("id") == rule["step_id"]
                ),
                ABSENT,
            )
        expected = rule.get("value", rule.get("expected", ABSENT))
        actual = lookup(source, path) if isinstance(path, str) and path else ABSENT
        if actual == MASK or (
            isinstance(path, str) and redact_secrets({path: 0})[path] == MASK
        ):
            rule = {
                k: MASK if k in ("value", "expected") else v for k, v in rule.items()
            }
            expected = MASK
        ok = check(op, actual, expected) if path and isinstance(path, str) else None
        status = "unknown" if ok is None else "pass" if ok else "fail"
        evidence = {"path": path, "present": actual is not ABSENT}
        results.append(
            {
                "rule": rule,
                "status": status,
                "expected": None if expected is ABSENT else expected,
                "actual": None if actual is ABSENT else actual,
                "evidence": evidence,
            }
        )
    statuses = [r["status"] for r in results]
    verdict = (
        "unknown"
        if not statuses or "unknown" in statuses
        else "fail"
        if "fail" in statuses
        else "pass"
    )
    return {
        "verdict": verdict,
        "results": results,
        "evidence": [r["evidence"] for r in results],
    }
