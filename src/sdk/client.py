from urllib.parse import quote

import httpx


class AgentProbeClient:
    def __init__(
        self, base_url="http://127.0.0.1:8000", api_key: str = "dev-secret-token"
    ):
        self.headers = {"X-API-KEY": api_key}
        self.base = base_url.rstrip("/")

    def _request(self, method, path, **kwargs):
        r = httpx.request(
            method,
            self.base + path,
            headers=self.headers,
            trust_env=False,
            timeout=10,
            **kwargs,
        )
        r.raise_for_status()
        return r.json()

    def upload_trace(self, trace: dict) -> dict:
        return self._request("POST", "/traces", json=trace)

    def list_traces(self) -> list[dict]:
        return self._request("GET", "/traces")

    def get_trace(self, id: str) -> dict:
        return self._request("GET", "/traces/" + quote(id, safe=""))

    def run_assertion(self, trace_id: str, rules: list[dict]) -> dict:
        return self._request(
            "POST",
            "/traces/" + quote(trace_id, safe="") + "/assert",
            json={"rules": rules},
        )
