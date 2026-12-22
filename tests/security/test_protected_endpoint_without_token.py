import pytest
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.mark.parametrize(
    "path", ["/auth/me", "/dashboard", "/traces/my", "/scenarios/my"]
)
def test_no_token(path):
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    assert c.get(path).status_code == 401
    assert c.get("/traces").status_code == 200
    c.headers["Authorization"] = "Bearer invalid"
    assert c.get("/traces").status_code == 401


def test_headers():
    r = TestClient(app).get("/healthz")
    assert r.json() == {"status": "ok"}
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "no-store" in r.headers["Cache-Control"]
    assert "object-src 'none'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Content-Type-Options"] == "nosniff"
