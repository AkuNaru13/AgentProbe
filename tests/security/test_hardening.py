from fastapi.testclient import TestClient

from src.api import auth
from src.api.main import app


def test_headers_on_success_errors_and_docs(monkeypatch):
    c = TestClient(app, raise_server_exceptions=False)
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
