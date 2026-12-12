"""HTTP routes. POST /api/plan streams server-sent events typed in app.api.schemas."""

from collections.abc import AsyncIterable

from fastapi import APIRouter
from fastapi.sse import EventSourceResponse

from app.api.schemas import (
    Contact,
    DoneEvent,
    ErrorCode,
    ErrorEvent,
    Household,
    ModeEvent,
    PlanStreamEvent,
    Usage,
    UsageTotals,
)
from app.config import get_settings, today

router = APIRouter()

TREASURER = Contact(name="Wayne County Treasurer", phone="313-224-5990")


@router.post(
    "/api/plan",
    response_class=EventSourceResponse,
    summary="Research and build a property tax relief plan",
    description=(
        "Streams typed events (see PlanStreamEvent): mode, step, tool_call, tool_result, fact, "
        "conflict, plan, error, usage, done. The client reads the stream with fetch, because the "
        "browser EventSource is GET-only."
    ),
)
async def create_plan(household: Household) -> AsyncIterable[PlanStreamEvent]:
    # Phase 2 stub: the body is validated (422 on bad input), the agent arrives in phase 3.
    # The household is never logged or stored.
    del household
    settings = get_settings()
    yield ModeEvent(mode="replay" if settings.replay else "live", as_of=today(settings))
    yield ErrorEvent(
        code=ErrorCode.NOT_IMPLEMENTED,
        message="The research agent is not built yet. Call the Wayne County Treasurer for help.",
        retryable=False,
        contact=TREASURER,
    )
    yield DoneEvent(partial=True)


@router.get("/api/usage", summary="Running usage totals since the API started")
async def usage_totals() -> UsageTotals:
    zero = Usage(
        input_tokens=0,
        output_tokens=0,
        cache_read_input_tokens=0,
        cache_creation_input_tokens=0,
        tavily_credits=0,
        cost_usd=None,
        cache_hit_rate=None,
        latency_ms=0,
    )
    return UsageTotals(plans=0, usage=zero)
