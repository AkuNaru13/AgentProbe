from base64 import urlsafe_b64decode, urlsafe_b64encode

from fastapi.testclient import TestClient

from src.api import main


def test_register_burst_and_invalid_signature():
    with TestClient(main.app, headers={"X-API-KEY": "dev-secret-token"}) as client:
        data = {"email": "trial@example.com", "password": "Trial-password"}
        response = client.post("/auth/register", json=data)
        assert response.status_code == 200
        for attempt in range(2, 21):
            response_code = client.post("/auth/register", json=data).status_code
            assert response_code == (409 if attempt <= 5 else 429)
        token = response.json()["access_token"]
        client.headers["Authorization"] = "Bearer " + token
        assert client.get("/auth/me").status_code == 200
        prefix, signature = token.rsplit(".", 1)
        raw = bytearray(urlsafe_b64decode(signature + "="))
        raw[0] ^= 1
        changed = urlsafe_b64encode(raw).decode().rstrip("=")
        client.headers["Authorization"] = f"Bearer {prefix}.{changed}"
        assert client.get("/auth/me").status_code == 401


def test_csp_report_rotation_and_privacy(tmp_path, monkeypatch):
    path = tmp_path / "logs/csp.log"
    logger = main.report_logger(path)
    handler = logger.handlers[0]
    handler.maxBytes = 110
    monkeypatch.setattr(main, "reports", logger)
    monkeypatch.setattr(main, "report_path", path)
    try:
        with TestClient(main.app) as client:
            assert (
                "report-uri /csp-report"
                in client.get("/health").headers["Content-Security-Policy"]
            )
            assert client.post("/csp-report", json={}).status_code == 400
            assert (
                client.post("/csp-report", json={"data": "x" * 17000}).status_code
                == 413
            )
            for _ in range(6):
                r = client.post(
                    "/csp-report",
                    headers={"Content-Type": "application/csp-report"},
                    json={
                        "csp-report": {
                            "effective-directive": "script-src-elem",
                            "blocked-uri": "inline",
                            "script-sample": "private",
                            "document-uri": "private",
                        }
                    },
                )
                assert r.status_code == 204
        assert len(list(path.parent.glob("csp.log*"))) == 4
        assert "script-src-elem" in path.read_text()
        assert "private" not in path.read_text()
    finally:
        handler.close()
