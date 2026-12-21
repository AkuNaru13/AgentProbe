import json

import pytest

from src.agentprobe.assertions import evaluate
from src.agentprobe.demo_agent import run
from src.agentprobe.execution import InvalidStepError, TraceTooLargeError, execute_trace
from src.agentprobe.models import Trace, redact_secrets
from src.agentprobe.scenario import ScenarioMismatchError, run_scenario


@pytest.mark.parametrize(
    "op,val",
    [
        ("eq", "abc"),
        ("neq", "xyz"),
        ("gt", 1),
        ("lt", 5),
        ("contains", "bc"),
        ("regex", "^a"),
        ("missing", None),
    ],
)
def test_operator(op, val):
    trace = {} if op == "missing" else {"x": 3 if isinstance(val, int) else "abc"}
    assert evaluate(trace, [{"path": "x", "op": op, "value": val}])["verdict"] == "pass"


def test_priority():
    rules = [{"op": "eq", "path": x, "value": 1} for x in "abc"]
    r = evaluate({"a": 1, "b": 2}, rules)
    assert [x["status"] for x in r["results"]] == ["pass", "fail", "unknown"]
    assert r["verdict"] == "unknown"
    assert evaluate({"a": 1, "b": 2}, rules[:2])["verdict"] == "fail"


def test_redact():
    d = {"items": [{"MyAPI_KEY": 1, "ok": True}]}
    assert redact_secrets(d) == {"items": [{"MyAPI_KEY": "[REDACTED]", "ok": True}]}
    assert d["items"][0]["MyAPI_KEY"] == 1


def test_validate():
    d = run("ok").model_dump()
    d["steps"] *= 2
    with pytest.raises(ValueError):
        Trace(**d)
    d["steps"] = []
    with pytest.raises(ValueError):
        Trace(**d)
    assert Trace(**d, allow_empty=True).steps == []


def test_case(tmp_path):
    case = {
        "id": "a",
        "steps": [{"trace": run("a").model_dump()}],
        "expected": {
            "verdict": "pass",
            "rules": [{"path": "steps[0].action", "op": "contains", "value": "Check"}],
        },
    }
    p = tmp_path / "a.json"
    p.write_text(json.dumps(case))
    assert run_scenario(p)["pass"]
    case["expected"]["verdict"] = "fail"
    with pytest.raises(ScenarioMismatchError):
        run_scenario(case)


def test_limits():
    t = run("a")
    t.final_response = "a" * 102401
    with pytest.raises(TraceTooLargeError):
        execute_trace(t)
    t.steps[0].action = "a" * 2001
    with pytest.raises(InvalidStepError):
        execute_trace(t)
