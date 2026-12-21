from src.agentprobe.assertions import evaluate
from src.agentprobe.replay import compare_with_baseline, replay_trace


def test_replay():
    a, b = {"id": "a", "action": "ok"}, {"id": "b"}
    base = {"steps": [a, b]}
    assert replay_trace(base) == [a, b]
    assert compare_with_baseline(base, base)["verdict"] == "pass"
    for steps in [[b, a], [a], [a, b, {"id": "c"}], [dict(a, action="bad"), b]]:
        assert compare_with_baseline({"steps": steps}, base)["verdict"] == "fail"
    assert (
        evaluate(base, [{"op": "eq", "path": "steps.c.action", "value": "ok"}])[
            "verdict"
        ]
        == "unknown"
    )
