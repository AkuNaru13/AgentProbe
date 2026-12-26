from unittest.mock import patch

from tracevouch_sdk import TraceVouchClient


def test_import():
    assert TraceVouchClient.__module__ == "tracevouch_sdk.client"


def test_headers():
    client = TraceVouchClient(base_url="http://127.0.0.1:8000", api_key="dev-secret-token")
    assert client.headers == {"X-API-KEY": "dev-secret-token"}


@patch("tracevouch_sdk.client.httpx.request")
def test_requests(request):
    client = TraceVouchClient(api_key="synthetic")
    client.upload_trace({})
    client.list_traces()
    client.get_trace("example")
    client.run_assertion("example", [])
    assert request.call_count == 4
    for call in request.call_args_list:
        assert call.kwargs["headers"] == {"X-API-KEY": "synthetic"}
