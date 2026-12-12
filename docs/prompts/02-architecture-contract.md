# Prompt 02: Architecture and API contract (phase 2)

Run phase 2 of `docs/plan/plan.md` (steps 2.1 to 2.9). Phase 1 is done and its decisions are final unless the human vetoes them (`docs/plan/prd.md` section 12).

Read first: `CLAUDE.md`, `docs/standards.md`, `docs/plan/prd.md`, `docs/hld.md`, `docs/research/property-tax-facts.md`, `docs/plan/plan.md`.

Rules:
- Do the numbered steps in order and tick each in `docs/plan/done.md` after its check passes.
- Look up FastAPI and Pydantic details with Context7 before writing code; do not write Claude or Tavily calls in this phase.
- Never print, log or commit keys; never read `.env`.
- Keep `docs/hld.md`, `docs/api/openapi.json` and the tests in sync with every contract change; the sync hooks will remind you.
- Stop and ask if a fact needed for the contract is not in the facts file.

Finish with: the done check result (`ruff`, `mypy --strict`, `pytest`, snapshot current, no `[PRD]` or `[DECISION]` markers in the HLD, types generate), what changed, risks, and what phase 3 needs from the human. Append one line to the prompt roadmap in memory.
