from unittest.mock import patch

import pytest
from agentprobe_sdk import AgentProbeClient


@pytest.mark.parametrize(
    "method,path",
    [("list_my_traces", "/traces/my"), ("list_my_scenarios", "/scenarios/my")],
)
def test_page(method, path):
    sdk = AgentProbeClient()
    with patch("agentprobe_sdk.client.httpx.request") as request:
        request.return_value.json.return_value = {"access_token": "synthetic"}
        sdk.login("test@example.com", "test")
        getattr(sdk, method)(4, 2)
        assert request.call_args.args[1].endswith(path)
        assert (
            request.call_args.kwargs["headers"]["Authorization"] == "Bearer synthetic"
        )
        assert request.call_args.kwargs["params"] == {"limit": 4, "offset": 2}


def test_scene_uses_authenticated_get():
    sdk = AgentProbeClient(api_key="local-test")
    with patch("agentprobe_sdk.client.httpx.request") as request:
        request.return_value.json.return_value = {"access_token": "synthetic"}
        sdk.login("sample@example.com", "test")
        request.return_value.json.return_value = {"positions": []}
        assert sdk.get_scene_data(trace_id="order-1") == {"positions": []}
        assert request.call_args.args == ("GET", sdk.base + "/traces/order-1/visualize")
        assert request.call_args.kwargs["headers"] == {
            "X-API-KEY": "local-test",
            "Authorization": "Bearer synthetic",
        }
