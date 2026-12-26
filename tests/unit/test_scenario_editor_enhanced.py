import json
from unittest.mock import patch

from fastapi.testclient import TestClient
from tracevouch_sdk import TraceVouchClient

from src.api.main import app

client = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
step = {
    "id": "1",
    "agent_name": "Test",
    "observation": "pass",
    "action": "check",
    "expected_verdict": "pass",
}
record = {"name": "Sample", "steps": [step]}


def test_validation_only():
    assert client.post("/scenarios/validate", json=record).json() == {
        "valid": True,
        "errors": [],
    }
    errors = client.post(
        "/scenarios/validate", json={"name": " ", "steps": [{}]}
    ).json()
    assert not errors["valid"]
    assert any("steps.0.agent_name" in msg for msg in errors["errors"])
    assert client.get("/scenarios").json() == []


def test_mixed_import():
    response = client.post(
        "/scenarios/import", json=json.loads(json.dumps([record, record, {}]))
    ).json()
    assert len(response["created"]) == 1
    assert response["skipped"] == 1
    assert response["errors"][0].startswith("Item 3")
    assert client.get("/scenarios").json()[0]["steps"][0]["action"] == "check"


@patch("tracevouch_sdk.client.httpx.request")
def test_toolbar(request):
    sdk = TraceVouchClient(api_key="test")
    sdk.create_scenario("test", "", [step])
    sdk.update_scenario("1", record)
    sdk.run_scenario("1")
    sdk.delete_scenario("1")
    assert [c.args[0] for c in request.call_args_list] == [
        "POST",
        "PUT",
        "POST",
        "DELETE",
    ]
    assert all(
        c.kwargs["headers"] == {"X-API-KEY": "test"} for c in request.call_args_list
    )


def test_batch_auth():
    c = TestClient(app)
    for route in ("run", "validate", "import"):
        assert c.post("/scenarios/" + route, json={}).status_code == 401
    assert client.post("/scenarios/run", json={"ids": ["missing"]}).status_code == 404
