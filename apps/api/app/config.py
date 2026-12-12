"""Settings from the environment, falling back to the repo-root .env file."""

from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"

# Official sources only (docs/hld.md section 10, decision 2). Third-party sites are never sources.
OFFICIAL_DOMAINS = [
    "detroitmi.gov",
    "waynecountymi.gov",
    "waynemetro.org",
    "uchcdetroit.org",
    "michigan.gov",
]


class Prices(BaseModel):
    """USD per million tokens. One table so cost is computed in one place.

    Input, output and cache-read prices for claude-opus-5-5 come from the claude-api skill
    (cached 2026-09-25). cache_write and the Tavily credit price are unset until phase 3.1
    verifies them; cost is reported as unknown rather than guessed.
    """

    input: float = 4.0
    output: float = 20.0
    cache_read: float = 0.20
    cache_write: float | None = None
    tavily_credit_usd: float | None = None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_ignore_empty=True, extra="ignore")

    tavily_api_key: SecretStr = Field(min_length=1)
    # Optional: the Anthropic SDK can also use an `ant auth login` profile.
    anthropic_api_key: SecretStr | None = None
    claude_model: str = "claude-opus-5-5"
    # docs/standards.md: set effort explicitly (the Opus 5.5 default is medium).
    claude_effort: Literal["low", "medium", "high", "xhigh", "max"] = "medium"

    # Fact sources the agent may search and read (JSON list in the environment).
    allowed_domains: list[str] = Field(default_factory=lambda: list(OFFICIAL_DOMAINS), min_length=1)
    # Pins "today" for the demo video and replay fixtures (docs/plan/prd.md section 12, decision 3).
    as_of: date | None = None
    # Serve recorded responses instead of calling Claude and Tavily.
    replay: bool = False

    # Caps. Placeholders until phase 3.12 measures a real run (docs/plan/plan.md step 2.6).
    max_iterations: int = Field(default=12, ge=1, le=40)
    session_token_budget: int = Field(default=150_000, ge=10_000)
    rate_limit_per_minute: int = Field(default=6, ge=1)
    prices: Prices = Prices()


@lru_cache
def get_settings() -> Settings:
    return Settings()


def today(settings: Settings) -> date:
    """The date the product reasons about: the AS_OF override, else the real clock."""
    return settings.as_of or date.today()
