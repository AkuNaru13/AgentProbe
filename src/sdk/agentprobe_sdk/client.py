from urllib.parse import quote

import httpx

from .csv_import import parse_csv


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
            headers=kwargs.pop("headers", self.headers),
            trust_env=False,
            timeout=10,
            **kwargs,
        )
        r.raise_for_status()
        return None if r.status_code == 204 else r.json()

    def _authenticate(self, action, email, password):
        self.headers.pop("Authorization", None)
        result = self._request(
            "POST", "/auth/" + action, json={"email": email, "password": password}
        )
        self.headers["Authorization"] = "Bearer " + result["access_token"]
        return result

    def login(self, email: str, password: str) -> dict:
        return self._authenticate("login", email, password)

    def signup(self, email: str, password: str) -> dict:
        return self._authenticate("register", email, password)

    def get_me(self) -> dict:
        return self._request("GET", "/auth/me")

    def logout(self) -> None:
        if "Authorization" in self.headers:
            try:
                self._request("POST", "/auth/logout")
            finally:
                self.headers.pop("Authorization", None)

    def list_my_traces(self, limit=20, offset=0) -> dict:
        return self._request(
            "GET", "/traces/my", params={"limit": limit, "offset": offset}
        )

    def list_my_scenarios(self, limit=20, offset=0) -> dict:
        return self._request(
            "GET", "/scenarios/my", params={"limit": limit, "offset": offset}
        )

    def get_scene_data(self, trace_id: str) -> dict:
        """Return ordered step positions and verdicts for the signed-in user."""
        return self._request(
            "GET", "/traces/" + quote(trace_id, safe="") + "/visualize"
        )

    def upload_trace(self, trace: dict) -> dict:
        return self._request("POST", "/traces", json=trace)

    def validate_trace(self, trace: dict) -> dict:
        return self._request("POST", "/traces/validate", json=trace)

    def import_trace_csv(self, csv_text: str) -> dict:
        """Inspect CSV rows offline without uploading or saving a trace."""
        return parse_csv(csv_text)[0]

    def list_traces(self) -> list[dict]:
        return self._request("GET", "/traces")

    def get_trace(self, id: str) -> dict:
        return self._request(
            "GET", "/traces/by-id/my" if id == "my" else "/traces/" + quote(id, safe="")
        )

    def run_assertion(self, trace_id: str, rules: list[dict]) -> dict:
        return self._request(
            "POST",
            "/traces/" + quote(trace_id, safe="") + "/assert",
            json={"rules": rules},
        )

    def list_scenarios(self, limit: int | None = None, offset: int = 0) -> list[dict]:
        params = {"offset": offset}
        if limit is not None:
            params["limit"] = limit
        return self._request("GET", "/scenarios", params=params)

    def get_scenario(self, id: str) -> dict:
        return self._request("GET", "/scenarios/" + quote(id, safe=""))

    def run_scenarios(self, ids: list[str]) -> dict:
        return self._request("POST", "/scenarios/run", json={"ids": ids})

    def create_scenario(self, name: str, description: str, steps: list[dict]) -> dict:
        return self._request(
            "POST",
            "/scenarios",
            json={"name": name, "description": description, "steps": steps},
        )

    def update_scenario(self, id: str, payload: dict) -> dict:
        return self._request("PUT", "/scenarios/" + quote(id, safe=""), json=payload)

    def delete_scenario(self, id: str) -> None:
        self._request("DELETE", "/scenarios/" + quote(id, safe=""))

    def run_scenario(self, id: str, api_key: str | None = None) -> dict:
        headers = (
            self.headers if api_key is None else {**self.headers, "X-API-KEY": api_key}
        )
        return self._request(
            "POST", "/scenarios/" + quote(id, safe="") + "/run", headers=headers
        )
