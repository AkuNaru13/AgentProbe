from unittest.mock import patch

from agentprobe_sdk import AgentProbeClient
from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
step = {
    "id": "1",
    "agent_name": "test",
    "action": {"token": "synthetic"},
    "observation": "pass",
    "expected_verdict": "pass",
}
form = {"name": "Review", "steps": [step]}


def test_submit():
    response = client.post("/scenarios", json=form)
    assert response.status_code == 201
    assert response.json()["steps"][0]["action"]["token"] == "[REDACTED]"
    assert client.get("/scenarios").json() == [response.json()]


def test_duplicate():
    client.post("/scenarios", json=form)
    assert (
        client.post("/scenarios", json=dict(form, name=" REVIEW ")).status_code == 409
    )


def test_invalid():
    assert client.post("/scenarios", json=dict(form, name="  ")).status_code == 422
    assert (
        client.post("/scenarios", json=dict(form, steps=[step, step])).status_code
        == 422
    )
    assert TestClient(app).get("/scenarios").status_code == 401


@patch("agentprobe_sdk.client.httpx.request")
def test_sdk(request):
    sdk = AgentProbeClient(api_key="custom")
    sdk.create_scenario("Review", "", [step])
    sdk.list_scenarios()
    sdk.update_scenario("1", form)
    sdk.run_scenario("1", api_key="override")
    request.return_value.status_code = 204
    assert sdk.delete_scenario("1") is None
    assert [c.args[0] for c in request.call_args_list] == [
        "POST",
        "GET",
        "PUT",
        "POST",
        "DELETE",
    ]
    assert [c.kwargs["headers"]["X-API-KEY"] for c in request.call_args_list] == [
        "custom",
        "custom",
        "custom",
        "override",
        "custom",
    ]
