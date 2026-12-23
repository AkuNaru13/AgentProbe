from contextlib import closing

import jwt
from fastapi.testclient import TestClient

from src.api import auth
from src.api.main import app


def test_headers_on_success_errors_and_docs(monkeypatch):
    c = TestClient(app, raise_server_exceptions=False)
    directives = c.get("/health").headers["Content-Security-Policy"].split(";")
    assert {
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data:",
        "connect-src 'self'",
        "font-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
        "report-uri /csp-report",
    } <= {rule.strip() for rule in directives}
    docs = c.get("/docs")
    assert docs.status_code == 200
    nonce = docs.headers["Content-Security-Policy"].split("'nonce-")[1].split("'")[0]
    assert docs.text.count(f'nonce="{nonce}"') == 2
    assert nonce not in c.get("/docs").text

    def fail(*args):
        raise RuntimeError("private")

    monkeypatch.setattr(auth, "accounts", fail)
    error = c.post("/auth/login", headers={"X-API-KEY": "dev-secret-token"}, json={})
    assert error.status_code == 500 and "private" not in error.text
    for r in (
        docs,
        error,
        c.head("/health"),
        c.get("/missing"),
        c.get("/health", headers={"Origin": "https://example.org"}),
    ):
        assert r.headers["X-Content-Type-Options"] == "nosniff"
        assert r.headers["X-Frame-Options"] == "DENY"
        assert r.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
        policy = r.headers["Content-Security-Policy"]
        for rule in (
            "default-src 'self'",
            "connect-src 'self'",
            "object-src 'none'",
            "form-action 'self'",
            "frame-ancestors 'none'",
            "img-src 'self' data:",
        ):
            assert rule in policy
        assert "unsafe-inline" not in policy.split("script-src")[1].split(";")[0]


def test_password_bytes_cost_and_session_revocation():
    with TestClient(app, headers={"X-API-KEY": "dev-secret-token"}) as c:
        data = {"email": "boundary@example.com", "password": "é" * 36}
        assert (
            c.post(
                "/auth/register", json={**data, "password": data["password"] + "a"}
            ).status_code
            == 422
        )
        token = c.post("/auth/register", json=data).json()["access_token"]
        claims = jwt.decode(token, auth.SECRET, algorithms=["HS256"])
        assert claims["exp"] - claims["iat"] == 3600
        with closing(auth.accounts()) as db:
            hashed, expiry = db.execute(
                "SELECT hashed_password, expires FROM users JOIN sessions ON users.id=user_id"
                " WHERE sessions.id=?",
                (claims["jti"],),
            ).fetchone()
        assert hashed.split(b"$")[2] == b"12"
        assert expiry == claims["exp"]
        c.headers["Authorization"] = f"Bearer {token}"
        assert c.get("/auth/me").status_code == 200
        assert c.post("/auth/logout").status_code == 204
        assert c.get("/auth/me").status_code == 401


def test_successful_auth_window_boundaries(monkeypatch):
    start = int(auth.time.time())
    with TestClient(app, headers={"X-API-KEY": "dev-secret-token"}) as c:
        for action, limit in (("register", 5), ("login", 10)):
            for i in range(limit + 2):
                offset = 0 if i < limit else 59 if i == limit else 60
                monkeypatch.setattr(auth.time, "time", lambda t=start + offset: t)
                data = {
                    "email": f"trial{i if action == 'register' else 0}@example.com",
                    "password": "Synthetic-trial",
                }
                response = c.post(f"/auth/{action}", json=data)
                assert response.status_code == (429 if i == limit else 200)
                if i == limit:
                    assert response.headers["Retry-After"] == "1"
                if offset == 60:
                    assert int(response.headers["X-RateLimit-Remaining"]) == limit - 1


def test_login_window_and_registration_policy(monkeypatch):
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    for i in range(11):
        r = c.post("/auth/login", json={})
        assert r.status_code == (422 if i < 10 else 429)
    assert r.headers["X-RateLimit-Limit"] == "10"
    assert 0 < int(r.headers["Retry-After"]) <= 60
    for password in ("1234567", "1234 5678", "1234\t5678", "1234\u20035678"):
        r = c.post(
            "/auth/register", json={"email": "test@example.com", "password": password}
        )
        assert r.status_code == 422 and "no whitespace" in r.json()["detail"]
    data = {"email": "test@example.com", "password": "12345678"}
    assert c.post("/auth/register", json=data).status_code == 200
    now = auth.time.time()
    monkeypatch.setattr(auth.time, "time", lambda: now + 61)
    assert c.post("/auth/login", json=data).status_code == 200
