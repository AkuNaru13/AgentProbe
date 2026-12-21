import pytest

from src.agentprobe.assertions import evaluate
from src.agentprobe.demo_agent import run
from src.agentprobe.execution import run_scenario
from src.agentprobe.regression import create_baseline, run_regression


@pytest.mark.parametrize(
    "key,status",
    [("order-cancel", "pass"), ("wrong-owner", "fail"), ("missing-owner", "unknown")],
)
def test_demo(key, status):
    baseline = create_baseline(run("order-cancel").model_dump())
    trace = run_scenario(run(key).model_dump())
    assert len(trace.metadata["step_timestamps"]) == len(trace.steps)
    assert (
        evaluate(
            trace.model_dump(),
            [{"op": "eq", "path": "steps.owner.observation.owned", "value": True}],
        )["verdict"]
        == status
    )
    assert run_regression(baseline, trace.model_dump())["verdict"] == (
        "pass" if status == "pass" else "fail"
    )
