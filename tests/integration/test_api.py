from fastapi.testclient import TestClient

from src.api.main import app


def test_api():
    c = TestClient(app, headers={"X-API-KEY": "dev-secret-token"})
    for name, status in zip(
        ["order-cancel", "wrong-owner", "missing-owner"], ["pass", "fail", "unknown"]
    ):
        r = c.post("/scenarios/" + name + "/run").json()
        assert r["verdict"] == status
        assert c.get("/traces/" + r["id"]).json()["result"]["verdict"] == status
    assert len(c.get("/traces").json()) == 3
    assert (
        c.post(
            "/traces/" + r["id"] + "/assert",
            json={"rules": [{"path": "name", "op": "missing"}]},
        ).json()["verdict"]
        == "fail"
    )
