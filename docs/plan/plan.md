# Plan: Detroit Property Tax Relief Navigator

Product: `docs/plan/prd.md`. Design: `docs/hld.md`. Facts: `docs/research/property-tax-facts.md`. Judging: Local impact (tiebreaker), It works, Real Claude + Tavily, Originality, Usefulness (`docs/hackathon/raw/claud-judge-criteria.jpeg`). Progress: `docs/plan/done.md`. Prompts: `docs/prompts/`.

Each phase has a goal, inputs, numbered steps, outputs and a done check. Step ids (2.3, 3.7, ...) are what `docs/plan/done.md` ticks. One skill per phase is the target format; skill names are proposals and are not created yet.

## Rules for every phase

- Read this plan, the previous phase's outputs, `CLAUDE.md` and `docs/standards.md` first. Read the `claude-api` skill before any Claude API code and `tavily-sdk` before any Tavily code; use Context7 for other libraries.
- Facts and product rules (`R1`, `R7`, `R8`, `R11`, `H19`, `G4`, `R12` in the facts file) are binding in code and prompts: no PAYS reduction percentage, no solid waste dollar figure, "cannot confirm" for 8 or more household members, "ask the Board of Review" for late 2026 filing, "call to confirm" for any 2027 date or status.
- Never print, log or commit keys; never read `.env`. No personal data in logs or fixtures; use the synthetic persona.
- After each step: run its check, tick it in `done.md`. After each phase: run the done check, update the docs named in `CLAUDE.md` "Keeping things in sync", append to the prompt roadmap.
- Stop and ask the human when: a fact needed for code is not in the facts file; a live source contradicts the facts file; cost per plan exceeds the budget set in step 2.6; a decision in HLD section 10 turns out wrong.

## 1. PRD (done)

- Goal: a product definition the build can follow, built on verified facts.
- Steps: 1.1 verify facts live with Tavily on official pages; 1.2 write the facts table; 1.3 write the PRD; 1.4 write this plan and the done log; 1.5 resolve open questions with research (round 2); 1.6 move plan docs to `docs/plan/` and add sync hooks.
- Outputs: `docs/research/property-tax-facts.md`, `docs/plan/prd.md`, `docs/plan/plan.md`, `docs/plan/done.md`.
- Done when: every PRD number traces to the facts table; open items are listed. Met 2026-12-12.
- Proposed skill: `prd-writer`.

## 2. Architecture and API contract

- Goal: a final design and a typed, tested API contract the backend and frontend build against in parallel.
- Inputs: PRD, `docs/hld.md`, `docs/standards.md`, PRD section 12 decisions.
- Steps:
  - 2.1 Baseline: run `./scripts/preflight.sh`, `uv sync`, then `pytest`, `ruff`, `mypy`; all green before changes.
  - 2.2 Reconcile `docs/hld.md` with the PRD: status line, resolved decisions, SSE over POST via `fastapi.sse.EventSourceResponse` and a fetch-based client (browser `EventSource` is GET-only), tool set, allowlist.
  - 2.3 Extend `config.py`: allowlist, `AS_OF` date override, loop and token caps, replay flag, price table; keep boot-time validation.
  - 2.4 Write contract models in `app/api/schemas.py`: `Household` (bounded, enums where possible), `Fact`, `ProgramResult`, `Conflict`, `ActionStep`, `Plan`, `Usage`, and the SSE event union discriminated by `type`.
  - 2.5 Add routes: `POST /api/plan` (validates `Household`, streams SSE; stub emits an `error` event `not_implemented` and `done`) and `GET /api/usage`; document the event schema in OpenAPI.
  - 2.6 Decide and record the per-plan cost and token budget (placeholder from the price table; measured in 3.12).
  - 2.7 Export OpenAPI to `docs/api/openapi.json` with `scripts/export_openapi.py`; add a snapshot test that fails when the file is stale.
  - 2.8 Tests: schema bounds, event union round trip, route validation (422 on bad input), snapshot, config.
  - 2.9 Check the types can be generated for the web app (`openapi-typescript` in a scratch dir, not committed).
- Outputs: HLD v1; `apps/api/app/api/schemas.py`, routes, config; `docs/api/openapi.json`; tests.
- Done when: `ruff`, `mypy --strict`, `pytest` pass; the OpenAPI snapshot is current; no `[PRD]` or `[DECISION]` markers remain in the HLD; types generate.
- Proposed skill: `architect`.

## 3. Backend

- Goal: a working agent API with a deterministic core and a replay mode.
- Inputs: HLD v1, `docs/api/openapi.json`, `claude-api` and `tavily-sdk` skills, facts file.
- Steps:
  - 3.1 Read the skills and Context7 docs for the exact SDK calls (Anthropic tool runner, `tavily-python`); note model, effort and fallback settings from `docs/standards.md`.
  - 3.2 Adapters: `integrations/tavily.py` (search with `include_domains`, `basic` depth, 5 results, timeouts, typed errors, credit logging) and `integrations/claude.py` (client, model from config, effort, refusal fallbacks, usage logging). Nothing else imports a vendor SDK.
  - 3.3 Observability: one structured log line per vendor call, price table and cost conversion, per-session token budget, per-IP rate limit.
  - 3.4 Eligibility engine (`domain/eligibility.py`): HOPE tier from a validated threshold table (1 to 7 members, 8 or more returns "cannot confirm"), assets cap, 10% tier rule, PAYS and Tax Relief Fund dependency on HOPE, foreclosure timeline from delinquent years, deadline logic against `AS_OF`; table-driven tests at every boundary.
  - 3.5 FactStore (`agent/facts.py`): validated facts with source URL and verbatim quote, allowlist check, conflict detector.
  - 3.6 Tools (`agent/tools.py`): `search_official`, `read_page`, `record_fact`, `flag_conflict`, `check_eligibility`; `strict: true`, result trimming, hard size caps.
  - 3.7 Agent loop (`agent/loop.py`): frozen system prompt and tool order with a cache breakpoint, `max_iterations`, handling of every `stop_reason`, append-only history, prompt-injection posture from HLD 4.4b.
  - 3.8 Plan builder (`domain/plan.py`): assemble the `Plan`, citation validator (every claim cites a fact id), one repair attempt, "could not verify" fallback, server-side ICS, product rules R1, R7, R8, R11.
  - 3.9 Wire `POST /api/plan` to the loop with SSE events, keepalive comment about every 15 seconds, client-disconnect handling; implement `GET /api/usage`.
  - 3.10 Replay: recorder and player; record fixtures from one live run of the synthetic persona; the stream announces replay mode.
  - 3.11 Failure-path tests: Tavily error, Claude error, refusal, `max_tokens`, loop cap, source conflict, deadline passed, off-allowlist URL, injected instruction in a page.
  - 3.12 Live smoke run with real keys for the demo persona; record tokens, credits, cost and cache hit rate; confirm `cache_read_input_tokens > 0` on turn two.
- Outputs: backend code and tests, fixtures, recorded cost numbers.
- Done when: `ruff`, `mypy --strict`, `pytest` pass; the live run produces a cited plan; replay works; every failure path shows a usable message.
- Proposed skill: `backend-builder`.

## 4. Frontend

- Goal: a Next.js UI that makes the agent's work visible and usable on a phone.
- Inputs: generated API types, PRD sections 4, 6 and 9, `frontend-design` skill.
- Steps:
  - 4.1 Scaffold `apps/web` (Next.js, TypeScript, Node 22); wire type generation from `docs/api/openapi.json`; add the lint and type-check scripts.
  - 4.2 Intake form: fields from `Household`, plain-language labels, validation messages, mobile first, keyboard accessible.
  - 4.3 SSE client using `fetch` streaming for the POST, parsing the typed event union, reconnect and abort handling.
  - 4.4 Live trace panel: steps, tool calls, recorded facts with source links.
  - 4.5 Plan view: screening per program, ordered action steps with dates, documents checklist, call script, "as of" date, screening disclaimer.
  - 4.6 Conflict banner and "cannot confirm" states; sources panel with every citation.
  - 4.7 Debug panel (cost, latency, cache hit rate, credits) and the replay banner.
  - 4.8 Reminders download (ICS from the backend), safe rendering of model and web text, links limited to http(s).
  - 4.9 Drive the demo path with the Playwright MCP at desktop and phone width; fix what it finds; accessibility pass (contrast, focus, labels).
- Outputs: `apps/web`, a run log of the browser check.
- Done when: type check and lint pass; the persona runs end to end in a real browser (live and replay); error states render safely.
- Proposed skill: `frontend-builder`.

## 5. QA, deploy and demo hardening

- Goal: the demo path never surprises us, on the deployed URL.
- Inputs: running app, PRD demo script and success criteria.
- Steps:
  - 5.1 Eval set: five synthetic households (tiers, 8-member case, no delinquency, missed deadline, near-foreclosure) checked against the facts table.
  - 5.2 Failure injection in the running app (kill network to Tavily, bad key, refusal, long page, injected text) and confirm the messages.
  - 5.3 Security pass: input limits, CORS, rate limit, sanitization, no data in logs or fixtures, allowlist enforced.
  - 5.4 Cost and cache numbers recorded in `docs/plan/done.md`; adjust the budget.
  - 5.5 Deploy the API to Render and the web app to Vercel with environment variables set in each platform; health check, SSE keepalive and warm-up verified; Cloud Run kept as the documented fallback.
  - 5.6 Re-record replay fixtures after the last change; confirm replay works against the deployed API.
  - 5.7 Run the full demo script in a real browser against the deployed URL, desktop and phone width.
  - 5.8 Re-verify the facts table against the live official pages (dates change); update facts, PRD and fixtures if anything moved.
- Outputs: eval results, deployed URLs, recorded numbers.
- Done when: standards "Done means" are met with a real-browser run after the last change, on the deployed app.
- Proposed skill: `qa-hardener`.

## 6. Repo polish and demo video

- Goal: what Claude reads and watches is clear.
- Inputs: deployed app, demo script, judging criteria.
- Steps:
  - 6.1 README: problem and evidence, architecture diagram, setup, the five judging criteria with where to see each, sources, limits and honest caveats.
  - 6.2 Docs tidy: HLD final, PRD status final, facts file dated, plan and done current, no stale claims (the hook checks references).
  - 6.3 Review the diff for correctness, security and leftover TODOs (`/code-review`, `/security-review`).
  - 6.4 Record the narrated 3-minute video following PRD section 9, replay mode ready as a fallback.
  - 6.5 Final clean-clone check: `./scripts/preflight.sh`, backend gates, web gates.
  - 6.6 Commit and push with the human's approval.
- Outputs: README, video, clean repo.
- Done when: a fresh clone runs from the README; README claims match the code; the video matches the PRD script.
- Proposed skill: `release-polisher`.

## Loop rule (draft, for later standards)

Each phase: read this plan and the previous phase's outputs, do the numbered steps in order, run each step's check, write results to `docs/plan/done.md`, append a line to the prompt roadmap. Do not start a phase until the previous done check passes. If a step fails twice, stop and report instead of working around it.
