import pytest

from src.tracevouch import regression, storage


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr("src.tracevouch.auth.API_TOKEN", "dev-secret-token")
    monkeypatch.setattr(storage, "DB", tmp_path / "test.db")
    monkeypatch.setattr(regression, "BASE", tmp_path / "baselines")
