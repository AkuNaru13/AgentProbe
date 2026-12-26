import json
from pathlib import Path

from .assertions import evaluate
from .execution import execute_trace
from .models import Trace, redact_secrets


class ScenarioMismatchError(ValueError):
    def __init__(self, report):
        self.report = report
        super().__init__("Scenario verdict mismatch")


def run_scenario(path):
    case = (
        json.loads(Path(path).read_text(encoding="utf8"))
        if not isinstance(path, dict)
        else path
    )
    expected = case["expected"]
    details = []
    for recording in case["steps"]:
        trace = Trace.model_validate(redact_secrets(recording["trace"]))
        original = trace.model_dump()
        execute_trace(trace)
        details.append(evaluate(original, expected["rules"]))
    verdicts = [d["verdict"] for d in details]
    report = {
        "scenario_id": case["id"],
        "pass": bool(details) and all(v == expected["verdict"] for v in verdicts),
        "verdicts": verdicts,
        "details": details,
    }
    if not report["pass"]:
        raise ScenarioMismatchError(report)
    return report
