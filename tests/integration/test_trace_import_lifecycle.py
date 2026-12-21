import json
from uuid import UUID

from fastapi.testclient import TestClient

from src.agentprobe import storage
from src.api.main import app

client = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})


def test_preview_save():
    trace = json.loads((storage.DATA / "demos/order_cancel.json").read_text())
    result = client.post("/traces/validate", json=trace).json()
    assert result["valid"] and len(result["redacted"]["steps"]) == 3
    assert not storage.DB.exists()
    assert client.post("/traces", json=result["redacted"]).status_code == 201
    assert len(client.get("/traces").json()) == 1


def test_csv_partial_preview():
    text = (
        ',Order,check,"{""api_key"":""private-value""}",pass\nx,Order,check,ok,invalid'
    )
    result = client.post("/traces/validate?csv=true", json={"csv_text": text}).json()
    assert not result["valid"] and result["counts"] == {
        "rows": 2,
        "valid": 1,
        "invalid": 1,
    }
    assert "Row 2" in result["errors"][0]
    step = result["redacted"]["steps"][0]
    assert UUID(step["id"]).version == 4
    assert step["observation"]["api_key"] == "[REDACTED]"
    assert not storage.DB.exists()
