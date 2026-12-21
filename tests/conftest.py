import pytest

from src.agentprobe import regression, storage


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr("src.agentprobe.auth.API_TOKEN", "dev-secret-token")
    monkeypatch.setattr(storage, "DB", tmp_path / "test.db")
    monkeypatch.setattr(regression, "BASE", tmp_path / "baselines")
