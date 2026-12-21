import httpx
import pytest

from src.api.main import app


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "key,status", [(None, 401), ("wrong", 401), ("dev-secret-token", 200)]
)
async def test_auth(key, status):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://localhost"
    ) as client:
        response = await client.get(
            "/traces", headers={"X-API-KEY": key} if key else {}
        )
        assert response.status_code == status
        assert response.json() == (
            [] if status == 200 else {"detail": "Invalid API key"}
        )


@pytest.mark.asyncio
async def test_custom(monkeypatch):
    monkeypatch.setattr("src.agentprobe.auth.API_TOKEN", "synthetic-custom")
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://localhost"
    ) as client:
        assert (await client.get("/health")).status_code == 200
        for path in [
            "/traces",
            "/traces/a/assert",
            "/traces/a/replay",
            "/scenarios/order-cancel/run",
        ]:
            assert (
                await client.post(
                    path, json={}, headers={"X-API-KEY": "dev-secret-token"}
                )
            ).status_code == 401
        assert (
            await client.get("/traces", headers={"X-API-KEY": "synthetic-custom"})
        ).status_code == 200
