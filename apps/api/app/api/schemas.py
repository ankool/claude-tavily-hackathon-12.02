"""API contract: request, plan and SSE event models.

These models are the OpenAPI contract (docs/api/openapi.json) the web app generates types from.
Rules from docs/research/property-tax-facts.md are enforced in later phases, not here:
no PAYS reduction percentage, no solid waste dollar figure, "cannot confirm" for 8 or more
household members, "ask the Board of Review" for late 2026 filing.
"""

from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_validator

FACT_ID = Field(pattern=r"^[A-Za-z0-9_-]{1,40}$")
TaxYear = Annotated[int, Field(ge=2010, le=2030)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Program(StrEnum):
    HOPE = "hope"
    PAYS = "pays"
    DETROIT_TAX_RELIEF_FUND = "detroit_tax_relief_fund"
    TREASURER_PAYMENT_PLAN = "treasurer_payment_plan"


class Likelihood(StrEnum):
    LIKELY = "likely"
    UNLIKELY = "unlikely"
    CANNOT_CONFIRM = "cannot_confirm"


class Urgency(StrEnum):
    NOW = "now"
    SOON = "soon"
    LATER = "later"


class ToolName(StrEnum):
    SEARCH_OFFICIAL = "search_official"
    READ_PAGE = "read_page"
    RECORD_FACT = "record_fact"
    FLAG_CONFLICT = "flag_conflict"
    CHECK_ELIGIBILITY = "check_eligibility"


class ErrorCode(StrEnum):
    NOT_IMPLEMENTED = "not_implemented"
    TAVILY_UNAVAILABLE = "tavily_unavailable"
    CLAUDE_UNAVAILABLE = "claude_unavailable"
    REFUSAL = "refusal"
    BUDGET_EXCEEDED = "budget_exceeded"
    RATE_LIMITED = "rate_limited"
    LOOP_CAP = "loop_cap"
    INTERNAL = "internal"


class Household(Strict):
    """What the resident tells us. Held in request memory only; never logged or stored."""

    owner_occupant: bool = Field(
        description="Owns the home and lives in it as the primary residence."
    )
    household_size: int = Field(
        ge=1, le=20, description="People living in the home, including children."
    )
    annual_income: int = Field(
        ge=0, le=10_000_000, description="Total household income in whole dollars."
    )
    income_dropped_20_percent: bool = Field(
        default=False, description="Household income fell 20% or more from the prior year."
    )
    assets: int = Field(
        ge=0, le=100_000_000, description="Savings, investments and other property, whole dollars."
    )
    delinquent_tax_years: list[TaxYear] = Field(
        default_factory=list,
        max_length=8,
        description="Tax years with unpaid property tax, such as 2024.",
    )
    filed_hope_before: bool = False
    has_principal_residence_exemption: bool = Field(
        default=False, description="A Principal Residence Exemption affidavit is on file."
    )
    language: Literal["en"] = "en"

    @field_validator("delinquent_tax_years")
    @classmethod
    def unique_sorted_years(cls, years: list[int]) -> list[int]:
        if len(set(years)) != len(years):
            raise ValueError("delinquent_tax_years must not repeat a year")
        return sorted(years)


class Contact(Strict):
    name: str = Field(max_length=120)
    phone: str | None = Field(default=None, max_length=40)
    email: str | None = Field(default=None, max_length=120)
    note: str | None = Field(default=None, max_length=300)


class Fact(Strict):
    """One cited fact read from an official page. The quote is verbatim from the source."""

    id: str = FACT_ID
    program: Program | None = None
    field: str = Field(
        max_length=80, description="What the fact is, for example hope_income_limit_100_2_persons."
    )
    value: str = Field(max_length=300)
    unit: str | None = Field(default=None, max_length=30)
    effective_date: date | None = None
    source_url: AnyHttpUrl
    quote: str = Field(min_length=1, max_length=600)
    read_on: date = Field(description="The as-of date when the agent read the page.")


class ConflictValue(Strict):
    fact_id: str = FACT_ID
    value: str = Field(max_length=300)
    source_url: AnyHttpUrl


class Conflict(Strict):
    id: str = FACT_ID
    program: Program | None = None
    field: str = Field(max_length=80)
    values: list[ConflictValue] = Field(min_length=2, max_length=6)
    note: str = Field(max_length=300)


class ProgramResult(Strict):
    program: Program
    likelihood: Likelihood
    tier_percent: int | None = Field(
        default=None, ge=0, le=100, description="HOPE exemption tier, when known."
    )
    summary: str = Field(max_length=500)
    fact_ids: list[str] = Field(default_factory=list, max_length=30)


class ActionStep(Strict):
    order: int = Field(ge=1, le=30)
    title: str = Field(max_length=160)
    detail: str = Field(max_length=800)
    urgency: Urgency
    due: date | None = None
    contact: Contact | None = None
    fact_ids: list[str] = Field(default_factory=list, max_length=30)


class DocumentItem(Strict):
    label: str = Field(max_length=200)
    verified: bool = Field(description="False when the item is not on the current official list.")
    fact_ids: list[str] = Field(default_factory=list, max_length=30)


class CallScript(Strict):
    contact: Contact
    say: str = Field(max_length=600)
    ask: list[str] = Field(max_length=8)


class Plan(Strict):
    as_of: date
    screening: list[ProgramResult]
    steps: list[ActionStep]
    documents: list[DocumentItem]
    call_scripts: list[CallScript]
    conflicts: list[Conflict] = Field(default_factory=list)
    facts: list[Fact] = Field(default_factory=list)
    unverified: list[str] = Field(
        default_factory=list, description="Things we could not confirm; call to confirm."
    )
    partial: bool = Field(
        default=False, description="True when the run stopped early (cap, budget or error)."
    )
    disclaimer: str = Field(max_length=300)


class Usage(Strict):
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cache_read_input_tokens: int = Field(ge=0)
    cache_creation_input_tokens: int = Field(ge=0)
    tavily_credits: float = Field(ge=0)
    cost_usd: float | None = Field(
        default=None, ge=0, description="Null when a price is not configured."
    )
    cache_hit_rate: float | None = Field(default=None, ge=0, le=1)
    latency_ms: int = Field(ge=0)


class UsageTotals(Strict):
    """Running totals since the API process started (nothing is persisted)."""

    plans: int = Field(ge=0)
    usage: Usage


# SSE events. The web client reads `type` and switches on it.


class ModeEvent(Strict):
    type: Literal["mode"] = "mode"
    mode: Literal["live", "replay"]
    as_of: date


class StepEvent(Strict):
    type: Literal["step"] = "step"
    message: str = Field(max_length=300)


class ToolCallEvent(Strict):
    type: Literal["tool_call"] = "tool_call"
    name: ToolName
    summary: str = Field(max_length=300)


class ToolResultEvent(Strict):
    type: Literal["tool_result"] = "tool_result"
    name: ToolName
    ok: bool
    summary: str = Field(max_length=300)
    source_urls: list[AnyHttpUrl] = Field(default_factory=list, max_length=10)


class FactEvent(Strict):
    type: Literal["fact"] = "fact"
    fact: Fact


class ConflictEvent(Strict):
    type: Literal["conflict"] = "conflict"
    conflict: Conflict


class PlanEvent(Strict):
    type: Literal["plan"] = "plan"
    plan: Plan


class ErrorEvent(Strict):
    type: Literal["error"] = "error"
    code: ErrorCode
    message: str = Field(max_length=300, description="Safe to show to the resident.")
    retryable: bool
    contact: Contact | None = Field(default=None, description="Who to call instead.")


class UsageEvent(Strict):
    type: Literal["usage"] = "usage"
    usage: Usage


class DoneEvent(Strict):
    type: Literal["done"] = "done"
    partial: bool = False


PlanStreamEvent = Annotated[
    ModeEvent
    | StepEvent
    | ToolCallEvent
    | ToolResultEvent
    | FactEvent
    | ConflictEvent
    | PlanEvent
    | ErrorEvent
    | UsageEvent
    | DoneEvent,
    Field(discriminator="type"),
]
