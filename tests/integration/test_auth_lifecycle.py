from agentprobe_sdk import AgentProbeClient
from fastapi.testclient import TestClient

from src.api.main import app


def test_lifecycle(monkeypatch):
    c = TestClient(app)

    def request(method, url, **kwargs):
        kwargs.pop("trust_env")
        kwargs.pop("timeout")
        return c.request(method, url, **kwargs)

    monkeypatch.setattr("agentprobe_sdk.client.httpx.request", request)
    a, b = AgentProbeClient(), AgentProbeClient()
    args = ("one@example.com", "Synthetic test account")
    a.signup(*args)
    a.logout()
    a.login(*args)
    assert a.get_me()["email"] == args[0]
    assert c.get("/dashboard", headers=a.headers).is_success
    b.signup("two@example.com", args[1])
    a.upload_trace(
        {
            "id": "demo",
            "name": "Demo",
            "steps": [
                {
                    "id": "one",
                    "agent_name": "A",
                    "action": "test",
                    "observation": {"password": "private"},
                }
            ],
            "final_response": None,
        }
    )
    a.run_assertion("demo", [{"path": "steps.one.action", "op": "eq", "value": "test"}])
    scene = a.get_scene_data(trace_id="demo")
    assert scene["positions"][0]["verdict"] == "pass"
    route = "/traces/demo/visualize"
    assert c.post(route, headers=a.headers).json() == scene
    assert c.get(route, headers=b.headers).status_code == 404
    assert c.get(route, headers=AgentProbeClient().headers).status_code == 401
    assert (
        a.list_my_traces()["items"][0]["steps"][0]["observation"]["password"]
        == "[REDACTED]"
    )
    assert not b.list_my_traces()["items"] and not AgentProbeClient().list_traces()
    assert c.get("/traces/demo", headers=b.headers).status_code == 404
    item = a.create_scenario(
        "Private",
        "",
        [
            {
                "id": "x",
                "agent_name": "A",
                "action": "check",
                "observation": "pass",
                "expected_verdict": "pass",
            }
        ],
    )
    assert a.list_my_scenarios()["items"] == [item] and not b.list_scenarios()
    assert c.delete("/scenarios/" + item["id"], headers=b.headers).status_code == 404
    headers = a.headers.copy()
    a.logout()
    assert c.get("/dashboard", headers=headers).status_code == 401
    assert "Authorization" not in a.headers
