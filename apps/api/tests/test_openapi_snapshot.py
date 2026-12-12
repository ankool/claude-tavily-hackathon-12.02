import json
from pathlib import Path

from app.main import app

SNAPSHOT = Path(__file__).resolve().parents[3] / "docs" / "api" / "openapi.json"
REGENERATE = "uv run --project apps/api python scripts/export_openapi.py"
CONTRACT_SCHEMAS = (
    "ModeEvent",
    "StepEvent",
    "ToolCallEvent",
    "ToolResultEvent",
    "FactEvent",
    "ConflictEvent",
    "PlanEvent",
    "ErrorEvent",
    "UsageEvent",
    "DoneEvent",
    "Household",
    "Plan",
)


def test_openapi_snapshot_is_current() -> None:
    """docs/api/openapi.json is the contract the web app generates types from."""
    expected = json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n"

    assert SNAPSHOT.exists(), f"run: {REGENERATE}"
    assert SNAPSHOT.read_text() == expected, f"API contract changed. Regenerate it: {REGENERATE}"


def test_every_event_schema_is_in_the_contract() -> None:
    schemas = app.openapi()["components"]["schemas"]

    for name in CONTRACT_SCHEMAS:
        assert name in schemas
