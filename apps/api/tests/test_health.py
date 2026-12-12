import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model": "claude-opus-5-5"}


def test_startup_fails_without_tavily_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TAVILY_API_KEY")

    with pytest.raises(ValidationError), TestClient(app):
        pass
