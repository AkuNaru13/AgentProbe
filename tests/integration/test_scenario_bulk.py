import json

import pytest
from agentprobe_sdk import AgentProbeClient
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.fixture
def sdk(monkeypatch):
    c = TestClient(app)

    def request(method, url, **kw):
        return c.request(
            method,
            url,
            headers=kw["headers"],
            params=kw.get("params"),
            json=kw.get("json"),
        )

    monkeypatch.setattr("agentprobe_sdk.client.httpx.request", request)
    return AgentProbeClient()


def test_batch(sdk):
    ids = []
    verdicts = ["pass", "fail", "unknown"]
    for v in verdicts:
        step = {
            "id": "1",
            "agent_name": "A",
            "action": "check",
            "observation": v,
            "expected_verdict": "pass",
        }
        ids.append(sdk.create_scenario(v, "", [step])["id"])
    assert sdk.run_scenarios(ids) == {
        "results": [{"id": k, "verdict": v} for k, v in zip(ids, verdicts, strict=True)]
    }
    assert sdk.list_scenarios(limit=1, offset=1) == [sdk.get_scenario(ids[1])]


def test_modified_import(sdk):
    step = {
        "id": "1",
        "agent_name": "A",
        "action": "check",
        "observation": "pass",
        "expected_verdict": "pass",
    }
    original = sdk.create_scenario("Test", "", [step])
    records = json.loads(json.dumps(sdk.list_scenarios()))
    records[0]["name"] = "Copy"
    records[0]["steps"][0]["observation"] = "fail"
    result = (
        TestClient(app, headers=sdk.headers)
        .post("/scenarios/import", json=[original, *records])
        .json()
    )
    assert result["skipped"] == 1
    assert [s["name"] for s in sdk.list_scenarios()] == ["Copy", "Test"]
    assert sdk.run_scenario(result["created"][0]["id"])["verdict"] == "fail"
