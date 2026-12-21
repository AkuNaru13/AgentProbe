"""Parse CSV locally without requiring a server or HTTP client."""

import csv
import io
import json
from uuid import uuid4

COLUMNS = ["step_id", "agent_name", "action", "observation", "expected_verdict"]


def cell(text):
    # Preserve ordinary text. Structured cells participate in key-based masking.
    if text.lstrip().startswith(("{", "[")):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
    return text


def parse_csv(text: str) -> tuple[dict, list[dict], list[str]]:
    reader = csv.reader(
        io.StringIO(text.removeprefix("\ufeff"), newline=""), strict=True
    )
    steps, verdicts, errors = [], [], []
    seen = set()
    rows = 0
    first = True
    try:
        for fields in reader:
            if not fields:
                continue
            values = [v.strip() for v in fields]
            header = first and [v.lower() for v in values] == COLUMNS
            first = False
            if header:
                continue
            rows += 1
            prefix = f"Row {rows}: "
            if len(fields) != len(COLUMNS):
                errors.append(prefix + "expected five columns")
                continue
            key, agent, action, observation, verdict = values
            key = key or str(uuid4())
            verdict = verdict.lower()
            problems = []
            if len(key) > 128 or key in seen:
                problems.append("step_id must be unique and at most 128 characters")
            if not agent:
                problems.append("agent_name is required")
            if not action:
                problems.append("action is required")
            if not observation:
                problems.append("observation is required")
            if verdict not in ("pass", "fail", "unknown"):
                problems.append("expected_verdict must be pass, fail or unknown")
            if problems:
                errors.append(prefix + "; ".join(problems))
                continue
            step = {
                "id": key,
                "agent_name": agent,
                "action": cell(fields[2]),
                "observation": cell(fields[3]),
                "error": None,
            }
            if len(json.dumps(step, ensure_ascii=False, separators=(",", ":"))) > 2000:
                errors.append(prefix + "step exceeds 2,000 characters")
                continue
            seen.add(key)
            steps.append(step)
            verdicts.append(verdict)
    except (csv.Error, ValueError, RecursionError):
        if rows == len(steps) + len(errors):
            rows += 1
        errors.append(f"Row {rows}: malformed CSV or structured field")
    if not rows:
        errors.append("No data rows found")
    summary = {
        "rows": rows,
        "valid": len(steps),
        "invalid": rows - len(steps),
        "errors": errors,
    }
    return summary, steps, verdicts
