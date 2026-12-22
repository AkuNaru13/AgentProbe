import pytest
from fastapi.testclient import TestClient

from src.agentprobe.demo_agent import run
from src.api.main import app


@pytest.mark.parametrize(
    "action", ["' UNION SELECT NULL --", "' OR '1'='1", "'); DROP TABLE traces; --"]
)
def test_sql_text_round_trip(action):
    with TestClient(app, headers={"X-API-KEY": "dev-secret-token"}) as client:
        first = run("original").model_dump()
        assert client.post("/traces", json=first).status_code == 201
        second = run("literal")
        second.steps[0].action = action
        assert client.post("/traces", json=second.model_dump()).status_code == 201
        response = client.get("/traces/literal")
        assert response.status_code == 200
        assert "sqlite" not in response.text.lower()
        assert response.json()["steps"][0]["action"] == action
        assert client.get("/traces/original").json()["steps"] == first["steps"]
        assert len(client.get("/traces").json()) == 2
