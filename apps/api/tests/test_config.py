from datetime import date

import pytest
from pydantic import ValidationError

from app.config import OFFICIAL_DOMAINS, Settings, get_settings, today


def test_defaults_are_official_sources_only() -> None:
    settings = get_settings()

    assert settings.allowed_domains == OFFICIAL_DOMAINS
    assert "detroitmi.gov" in settings.allowed_domains
    assert settings.claude_effort == "medium"
    assert settings.replay is False
    assert settings.as_of is None


def test_as_of_pins_today(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AS_OF", "2026-12-12")

    assert today(get_settings()) == date(2026, 12, 12)


def test_today_uses_the_clock_without_override() -> None:
    assert today(get_settings()) == date.today()


def test_allowed_domains_can_be_overridden(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALLOWED_DOMAINS", '["detroitmi.gov"]')

    assert get_settings().allowed_domains == ["detroitmi.gov"]


def test_empty_allowlist_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALLOWED_DOMAINS", "[]")

    with pytest.raises(ValidationError):
        Settings()


def test_unknown_prices_stay_unknown() -> None:
    prices = get_settings().prices

    assert prices.cache_write is None
    assert prices.tavily_credit_usd is None
