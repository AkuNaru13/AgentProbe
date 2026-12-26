import json

import pytest
from fastapi.testclient import TestClient
from tracevouch_sdk import TraceVouchClient

from src.api.main import app
from src.tracevouch.storage import DATA


@pytest.fixture
def sdk(monkeypatch):
    client = TestClient(app)
    monkeypatch.setattr(
        "tracevouch_sdk.client.httpx.request",
        lambda method, url, **kw: client.request(
            method, url, headers=kw["headers"], json=kw.get("json")
        ),
    )
    return TraceVouchClient()


def test_lifecycle(sdk):
    item = sdk.create_scenario(
        "Approve",
        "",
        [
            {
                "id": "first",
                "agent_name": "shop",
                "action": "check",
                "observation": "pass",
                "expected_verdict": "pass",
            }
        ],
    )
    key = item["id"]
    report = sdk.run_scenario(key)
    assert report["verdict"] == "pass" and report["matched"]
    item["steps"][0]["observation"] = "fail"
    sdk.update_scenario(key, item)
    assert not sdk.run_scenario(key)["matched"]
    sdk.delete_scenario(key)
    assert sdk.list_scenarios() == []


def test_import(sdk):
    key = sdk.upload_trace(json.loads((DATA / "demos/order_cancel.json").read_text()))[
        "id"
    ]
    trace = sdk.get_trace(key)
    item = sdk.create_scenario(
        trace["name"],
        trace["final_response"],
        [dict(s, expected_verdict="unknown") for s in trace["steps"]],
    )
    result = sdk.run_scenario(item["id"])
    assert result["matched"] and result["verdict"] == "unknown"
