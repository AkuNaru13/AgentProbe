from unittest.mock import patch

from agentprobe_sdk import AgentProbeClient


def test_import():
    assert AgentProbeClient.__module__ == "agentprobe_sdk.client"


def test_headers():
    client = AgentProbeClient(base_url="http://127.0.0.1:8000", api_key="dev-secret-token")
    assert client.headers == {"X-API-KEY": "dev-secret-token"}


@patch("agentprobe_sdk.client.httpx.request")
def test_requests(request):
    client = AgentProbeClient(api_key="synthetic")
    client.upload_trace({})
    client.list_traces()
    client.get_trace("example")
    client.run_assertion("example", [])
    assert request.call_count == 4
    for call in request.call_args_list:
        assert call.kwargs["headers"] == {"X-API-KEY": "synthetic"}
