import json
import sys

from fastapi.testclient import TestClient
from tracevouch_sdk import TraceVouchClient

from src.api.main import app
from src.cli.__main__ import main
from src.tracevouch.demo_agent import run


def test_client(monkeypatch):
    c = TestClient(app)
    monkeypatch.setattr(
        "tracevouch_sdk.client.httpx.request",
        lambda method, url, **kw: c.request(
            method, url, headers=kw["headers"], json=kw.get("json")
        ),
    )
    sdk = TraceVouchClient()
    key = sdk.upload_trace(run("sample").model_dump())["id"]
    assert sdk.get_trace(key)["id"] == key
    assert (
        sdk.run_assertion(
            key, [{"op": "eq", "path": "final_response", "value": "Cancelled"}]
        )["verdict"]
        == "pass"
    )
    assert sdk.list_traces()[0]["result"]["verdict"] == "pass"


def test_cli(tmp_path, monkeypatch):
    f = tmp_path / "trace.json"
    f.write_text(run("sample").model_dump_json())

    def call(*args):
        monkeypatch.setattr(sys, "argv", ["cli", *args])
        return main()

    assert call("create-baseline", str(f)) == 0
    assert call("list-baselines") == 0
    assert call("regression", "sample", str(f)) == 0
    f.write_text(json.dumps(run("wrong-owner").model_dump()))
    assert call("regression", "sample", str(f)) == 1
