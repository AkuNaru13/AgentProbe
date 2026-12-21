import time
from uuid import uuid4

import httpx


def test_authenticated_trace():
    with httpx.Client(
        base_url="http://127.0.0.1:8000",
        headers={"X-API-KEY": "ci-test-token"},
        trust_env=False,
        timeout=5,
    ) as client:
        for attempt in range(40):
            try:
                health = client.get("/health")
                break
            except httpx.ConnectError:
                if attempt == 39:
                    raise
                time.sleep(0.25)
        assert health.status_code == 200
        key = uuid4().hex
        upload = client.post(
            "/traces",
            json={
                "id": key,
                "name": "integration",
                "final_response": "ok",
                "steps": [
                    {
                        "id": "1",
                        "agent_name": "test",
                        "action": "noop",
                        "observation": "ok",
                    }
                ],
            },
        )
        assert upload.status_code == 201
        assert upload.json()["id"] == key
        result = client.post(
            f"/traces/{key}/assert",
            json={"rules": [{"path": "final_response", "op": "eq", "value": "ok"}]},
        )
        assert result.status_code == 200
        assert result.json()["verdict"] == "pass"
