"""Run explicitly against a fresh CI server."""

import os
import time

import httpx


def test_live_api():
    with httpx.Client(
        base_url="http://127.0.0.1:8000", trust_env=False, timeout=3
    ) as client:
        for attempt in range(40):
            try:
                response = client.get("/health")
                break
            except httpx.ConnectError:
                if attempt == 39:
                    raise
                time.sleep(0.25)
        assert response.status_code == 200
        assert response.json() == {"ok": True}
        assert client.get("/traces").status_code == 401
        traces = client.get(
            "/traces", headers={"X-API-KEY": os.getenv("API_TOKEN", "dev-secret-token")}
        )
        assert traces.status_code == 200
        assert isinstance(traces.json(), list)
