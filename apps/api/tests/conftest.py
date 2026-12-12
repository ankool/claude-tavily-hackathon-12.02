from collections.abc import Iterator

import pytest

from app.config import Settings, get_settings


@pytest.fixture(autouse=True)
def isolated_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Keep tests independent of the developer's real .env and keys."""
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test")
    for name in ("CLAUDE_MODEL", "AS_OF", "REPLAY", "ALLOWED_DOMAINS"):
        monkeypatch.delenv(name, raising=False)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
