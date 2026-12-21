from unittest.mock import patch

from fastapi.testclient import TestClient

from src.agentprobe.demo_agent import run
from src.api.main import app


def test_action_is_data():
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    t = run("safe")
    t.steps[0].action = "; rm -rf /"
    with patch("os.system") as system, patch("subprocess.Popen") as proc:
        assert c.post("/traces", json=t.model_dump()).status_code == 201
        system.assert_not_called()
        proc.assert_not_called()
    assert c.post("/traces/safe/replay").json()[0]["action"] == t.steps[0].action
