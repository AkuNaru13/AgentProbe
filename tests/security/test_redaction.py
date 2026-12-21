from fastapi.testclient import TestClient

from src.agentprobe import storage
from src.agentprobe.demo_agent import run
from src.api.main import app


def test_secret():
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    t = run("secret")
    t.metadata["api_key"] = "sk-synthetic"
    assert c.post("/traces", json=t.model_dump()).status_code == 201
    assert c.get("/traces/secret").json()["metadata"]["api_key"] == "[REDACTED]"
    assert b"sk-synthetic" not in storage.DB.read_bytes()
