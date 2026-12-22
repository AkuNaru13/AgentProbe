from fastapi.testclient import TestClient

from src.api.main import app


def test_wrong_password():
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    data = {"email": "a@example.com", "password": "A local test password"}
    assert c.post("/auth/register", json=data).is_success
    data["password"] += "x"
    assert c.post("/auth/login", json=data).status_code == 401
