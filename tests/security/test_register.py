from fastapi.testclient import TestClient

from src.api.main import app


def test_register():
    c = TestClient(app)
    data = {"email": "Case@example.com", "password": "Synthetic local passphrase"}
    assert c.post("/auth/register", json=data).status_code == 401
    c.headers["X-API-KEY"] = "dev-secret-token"
    assert c.post("/auth/register", json=data).status_code == 200
    data["email"] = data["email"].lower()
    assert c.post("/auth/register", json=data).status_code == 409
    token = c.post("/auth/login", json=data).json()["access_token"]
    me = c.get("/auth/me", headers={"Authorization": "Bearer " + token}).json()
    assert set(me) == {"id", "email"} and me["email"] == data["email"]


def test_password_and_throttle():
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    for password in ["short", "😀" * 20, " " * 20, "x", "y", "z"]:
        r = c.post(
            "/auth/register", json={"email": "a@example.com", "password": password}
        )
        assert r.status_code == (429 if password == "z" else 422)
    assert int(r.headers["Retry-After"]) > 0


def test_expired_session_and_disabled_user():
    from contextlib import closing

    from src.api.auth import accounts

    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    data = {"email": "expiry@example.com", "password": "Synthetic local passphrase"}
    token = c.post("/auth/register", json=data).json()["access_token"]
    headers = {"Authorization": "Bearer " + token}
    with closing(accounts()) as db, db:
        db.execute("UPDATE sessions SET expires=0")
    assert c.get("/auth/me", headers=headers).status_code == 401
    token = c.post("/auth/login", json=data).json()["access_token"]
    with closing(accounts()) as db, db:
        db.execute("UPDATE users SET is_active=0")
    assert (
        c.get("/traces", headers={"Authorization": "Bearer " + token}).status_code
        == 401
    )
    assert c.post("/auth/login", json=data).status_code == 401
