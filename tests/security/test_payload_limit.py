import uvicorn
from fastapi.testclient import TestClient

from src.api.main import app


def test_limit():
    c = TestClient(app)
    assert c.post("/traces", content=b"x" * 1048577).status_code == 413
    assert c.get("/traces", headers={"host": "other.invalid"}).status_code == 400
    assert (
        c.get("/traces", headers={"origin": "https://other.invalid"}).status_code == 403
    )


def test_loopback():
    assert uvicorn.Config(app).host == "127.0.0.1"
