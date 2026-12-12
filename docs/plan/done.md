# Done log

Tick a step or phase only when its check in `docs/plan/plan.md` passes. Record the date, what changed and any open items.

## Phases

- [x] 1. PRD (2026-12-12): `docs/research/property-tax-facts.md`, `docs/plan/prd.md`, `docs/plan/plan.md`, this log. Round 2 (same day) resolved the PRD open questions with Tavily research. Still open (the agent says "call to confirm"): 2027 HOPE deadline, Tax Relief Fund 2027 status, Treasurer 2027 payment-plan date, solid waste fee figure, late-2026 filing at the Dec 15 Board of Review.
- Housekeeping (2026-12-12): plan docs moved to `docs/plan/` with every reference updated; sync hooks added (`.claude/settings.json`, `scripts/hooks/sync_check.py`, tested in `apps/api/tests/test_sync_hook.py`); plan rewritten with numbered steps and a deploy step; PRD, HLD and facts reconciled.
- [x] 2. Architecture and API contract (2026-12-12), see steps below
- [ ] 3. Backend
- [ ] 4. Frontend
- [ ] 5. QA, deploy and demo hardening
- [ ] 6. Repo polish and demo video

## Phase 2 steps (done)

- [x] 2.1 Baseline: preflight passed (tools, Python 3.14 env, Tavily and Anthropic keys accepted); `uv sync`, `pytest`, `ruff`, `mypy` green.
- [x] 2.2 HLD v1: status, `Household` fields (exact income and assets, delinquent tax years, no free text), SSE over POST with a fetch client, no `[PRD]` or `[DECISION]` markers left.
- [x] 2.3 `apps/api/app/config.py`: official-domain allowlist, `AS_OF`, replay flag, caps, effort, price table; `.env.example` updated.
- [x] 2.4 `apps/api/app/api/schemas.py`: `Household`, `Fact`, `Conflict`, `ProgramResult`, `ActionStep`, `Plan`, `Usage`, 10 SSE event models discriminated by `type`.
- [x] 2.5 `apps/api/app/api/routes.py`: `POST /api/plan` (validates, streams `mode`, `error` not_implemented, `done`) and `GET /api/usage`.
- [x] 2.6 Caps recorded in HLD section 10 (12 iterations, 150,000 tokens, 6 requests per minute, `claude-opus-5-5` at `medium`); placeholders until step 3.12. Cache-write and Tavily credit prices left unset on purpose.
- [x] 2.7 `scripts/export_openapi.py` writes `docs/api/openapi.json`; snapshot test keeps it current.
- [x] 2.8 Tests: 39 passing (config, schema bounds, event union, routes, snapshot, sync hook).
- [x] 2.9 Types generate: `openapi-typescript` 7.13.0 produced the schemas in a scratch directory. The generated TypeScript has no named event union, so the web app declares `PlanStreamEvent` itself (noted in HLD 3.2).

Phase 2 done check (2026-12-12): `ruff` clean, `mypy --strict` clean (13 files), `pytest` 39 passed, OpenAPI snapshot current, no `[PRD]` or `[DECISION]` markers in the HLD, types generate.

Open items carried to phase 3: verify the cache-write price and the Tavily credit price (step 3.1); confirm the Treasurer's PAYS wording and the March 31, 2027 derivation by phone before recording the demo.
