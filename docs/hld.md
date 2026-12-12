# High-level design: Detroit Property Tax Relief Navigator

Status: v1, 2026-12-12. Reconciled with `docs/plan/prd.md` v1.1 and `docs/research/property-tax-facts.md`; the decisions are in section 10. Built by phase 2 of `docs/plan/plan.md`; the API contract is `docs/api/openapi.json`.

## 1. Goal and constraints

A Detroit homeowner enters household facts and gets a cited, deadline-aware plan for property tax relief (HOPE exemption, Wayne County PAYS, Gilbert-funded relief, poverty exemption, assessment appeal). The agent researches current official pages with Tavily; code does the eligibility arithmetic; Claude writes the plain-language plan.

Constraints that shape everything:
- Judges read the repo and watch a recorded demo: the design must be legible, tested and demonstrable, not just clever.
- We host the Claude loop ourselves (Messages API tool runner), not the Agent SDK.
- Web content is untrusted data. No side effect without user approval. Keys stay server-side.
- No database and no stored personal data in v1.
- One day of build time: one agent, one happy path, one deploy.

## 2. System context

```mermaid
flowchart LR
  U[Resident browser] -->|household facts, SSE stream| W[Next.js web app]
  W -->|HTTPS + SSE| A[FastAPI API]
  A -->|Messages API| C[Claude]
  A -->|search / extract| T[Tavily]
  T --> O[Official pages: detroitmi.gov, Wayne County Treasurer, michigan.gov]
  A -.->|replay mode| F[(Recorded fixtures)]
```

## 3. Software architecture

### 3.1 Repo layout (target)

```
apps/api/app/
  main.py                 FastAPI app, lifespan config check
  config.py               pydantic-settings (exists)
  api/routes.py           POST /api/plan (SSE), GET /health, GET /api/usage
  api/schemas.py          Pydantic models = OpenAPI contract
  agent/loop.py           tool-runner loop, stop_reason handling, caps
  agent/prompts.py        frozen system prompt, tool descriptions
  agent/tools.py          tool handlers (thin; call adapters and domain)
  agent/facts.py          session FactStore (validated, cited)
  domain/eligibility.py   deterministic rules engine (pure functions)
  domain/plan.py          PlanDraft -> Plan assembly, citation validator, ICS
  integrations/claude.py  only module that imports `anthropic`
  integrations/tavily.py  only module that imports `tavily`
  obs/logging.py          one structured line per vendor call
  obs/budget.py           token/credit accounting, price table, rate limit
  replay/                 fixture recorder and player
apps/api/tests/           unit, contract, replay-based agent tests
apps/web/                 Next.js (TypeScript), types generated from OpenAPI
docs/api/openapi.json     exported contract (scripts/export_openapi.py; snapshot test keeps it current)
```

### 3.2 API contract (OpenAPI first)

| Endpoint | Purpose |
|---|---|
| `POST /api/plan` | Body: `Household` (owner-occupant yes/no, household size 1 to 20, annual household income as a number, income fell 20% or more yes/no, assets as a number, delinquent tax years as a list, filed HOPE before yes/no, principal residence exemption on file yes/no, language `en`). Returns `text/event-stream` via `fastapi.sse.EventSourceResponse` (works on POST; the web client reads it with `fetch`, because browser `EventSource` is GET-only). |
| `GET /api/usage` | Session cost, tokens, cache hit rate, Tavily credits (debug panel). |
| `GET /health` | Exists. |

The contract is exported to `docs/api/openapi.json` (`uv run --project apps/api python scripts/export_openapi.py`); a snapshot test fails when it is stale. Each event is a named schema (`ModeEvent`, `StepEvent`, ...) discriminated by `type`; the generated TypeScript has no named union, so the web app declares `PlanStreamEvent` from those schemas.

SSE event types (typed in the schema, rendered by the UI):
`step` (agent narration), `tool_call` (name, args summary), `tool_result` (trimmed summary and source URL), `fact` (recorded, with source and date read), `conflict` (two facts disagree), `plan` (final structured Plan), `error` (user-safe message and code), `usage`, `done`.

Input limits: max body size and bounded field ranges (PRD decision 1: exact income and assets, no bands). No free-text field in v1, which removes a prompt-injection surface; every input is a number, boolean, bounded list or enum.

### 3.3 Frontend

Next.js, one main screen: intake form (mobile first, plain language, language selector), live "what the agent is doing" trace, plan view (programs, eligibility screen, deadlines, documents, call script, "download reminders" ICS), sources panel with every citation, debug panel (cost, latency, cache hits, replay banner). Model and web text rendered as text or sanitized Markdown; only `http(s)` links. Accessibility: keyboard, contrast, reading level around grade 6 to 8 (PRD section 7).

## 4. Agentic design

### 4.1 Shape: one orchestrator agent, deterministic core

A single agent with a small tool set. Not multi-agent: one loop is easier to cap, test and explain on video. The judgment is split deliberately:

| Concern | Owner |
|---|---|
| Which programs to research for this household, where to look, what to read | Claude (decides) |
| Extracting thresholds and deadlines from pages into structured facts | Claude via `record_fact` (strict schema, must include source URL and a verbatim quote) |
| Detecting conflicts between sources | Claude flags, code verifies (same field, different value) |
| Eligibility arithmetic and date logic ("deadline passed, next step is...") | Code (`domain/eligibility.py`), never the model |
| Plain-language plan text | Claude, constrained to cite fact ids |
| Rejecting uncited or unsupported claims | Code validator |

### 4.2 Tools

| Tool | What it does | Guardrails |
|---|---|---|
| `search_official(query)` | Tavily search, `include_domains` = allowlist, `basic` depth, 5 results, snippets only | Allowlist **[DECISION: finalize from PRD facts table]**; result size cap; one URL per passage |
| `read_page(url, question)` | Tavily extract with a query to return only relevant chunks | URL must be on allowlist; hard cap on returned characters |
| `record_fact(program, field, value, unit, effective_date, source_url, quote)` | Writes to the session FactStore | `strict: true`; rejects off-allowlist or quote-less facts |
| `flag_conflict(fact_ids, note)` | Marks disagreement, surfaced to UI | Code re-checks it is a real mismatch |
| `check_eligibility()` | Runs the rules engine on household + recorded facts, returns per-program result with the fact ids used | Pure function; returns "insufficient facts" instead of guessing |

No tool writes, sends or spends. The only user-triggered output is a downloadable ICS file. If a write-type tool is ever added (for example prefilled forms), it needs an explicit approval step in the UI.

### 4.3 Loop and control

1. Build request: frozen system prompt and tool list (deterministic order, cache breakpoint), then household facts and today's date after the breakpoint.
2. Run the tool loop with `max_iterations`, a per-session token budget and a wall-clock timeout.
3. Handle every `stop_reason`: `end_turn` (validate and finish), `max_tokens` (one continuation, then degrade), `refusal` (user-safe message, no retry loop), `pause_turn` (resume).
4. Stage 2: after research, code runs `check_eligibility()`, then one final no-tool Claude call composes the `PlanDraft` from structured results only.
5. Validator checks that every claim cites a fact id and every fact has a source; failures trigger one repair attempt, then a plain "could not verify" section instead of an unsupported claim.

### 4.4 Context and cost

- Trim Tavily output before it enters history; history is append-only (shrink before appending, never after).
- Keep source URL with every passage.
- Log `input`, `output`, `cache_read`, `cache_creation` tokens per call; one price table in config; Tavily credits per call.
- Verify `cache_read_input_tokens > 0` on turn two; show it in the debug panel.
- In-process TTL cache for Tavily results during dev and demo to save credits.

### 4.4b Prompt-injection posture

Page text arrives only as tool results. The system prompt states that tool results are data. `record_fact` needs a verbatim quote from an allowlisted page, so an injected instruction cannot become a fact without a source. The agent has no tools with side effects, which bounds the damage of a successful injection.

### 4.5 Failure behavior (every row needs a usable user message)

| Failure | Behavior |
|---|---|
| Tavily error or timeout | One bounded retry in the adapter, then continue with other sources or say which program could not be checked |
| Claude error | SDK retries; then a typed error event and a "try again or use replay" message |
| Sources conflict | Show both values, source and date; do not pick one silently; point to the official office |
| Required fact missing | Program shown as "cannot confirm", with the phone number |
| Deadline passed | Show the next window, or "no window confirmed" |
| Budget or loop cap hit | Return partial plan with what was verified and say so |
| Refusal | User-safe message and human contact route |

## 5. Request flow

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as API
  participant C as Claude
  participant T as Tavily
  B->>A: POST /api/plan (Household)
  A->>A: validate, budget check, start SSE
  loop research (capped)
    A->>C: messages + tools
    C-->>A: tool_use search_official / read_page
    A->>T: search / extract (allowlisted)
    T-->>A: trimmed passages + URLs
    A-->>B: step, tool_call, tool_result
    C-->>A: tool_use record_fact / flag_conflict
    A-->>B: fact, conflict
  end
  A->>A: check_eligibility (code)
  A->>C: compose plan from structured results
  A->>A: validate citations
  A-->>B: plan, usage, done
```

## 6. Infrastructure and operations

**Topology:** one web deployment and one API deployment. No database, queue or object store in v1.

| Concern | Choice | Note |
|---|---|---|
| Web | Next.js on Vercel (decided; functions allow 300 s on Hobby [X4], plenty for a 60 to 90 s run) | Needs the API URL as build/runtime env; configure CORS on the API |
| API | One container on Render (decided; HTTP responses up to 100 minutes [X2]); fallback Cloud Run with the request timeout raised above the 5-minute default [X1] | Send an SSE comment keepalive about every 15 s; clients reconnect on deploys; use an always-on instance or warm it before recording |
| Secrets | Platform environment variables; `.env` locally (git-ignored) | Boot fails with a clear message if a key is missing (already implemented) |
| Config | `pydantic-settings`: model, caps, budgets, allowlist, replay flag | `CLAUDE_MODEL` default `claude-opus-5-5` per standards |
| State | In-memory per request; nothing persisted | Rate limit and budget are per instance (acceptable for a demo) |
| Observability | Structured JSON logs; debug panel; no personal data in logs | Request id on every line |
| Demo safety | Replay mode: recorded real responses served from fixtures; UI shows a "replaying" banner | Recorded once with synthetic persona data only |
| CI / local gates | `ruff`, `mypy --strict`, `pytest`, OpenAPI type generation check | "Done" also requires a real-browser run of the demo path |
| Limits | Request size cap, per-IP rate limit, per-session token budget | Message shown when hit |

**Cost envelope** to be measured in phase 3: tokens per plan, Tavily credits per plan, dollars per plan from the price table.

## 7. Security and privacy

- Household facts live only in request memory; not logged, not in fixtures (use a synthetic persona).
- Validate all input; exact income and assets are used for correct tier boundaries (PRD decision 1) and are never logged or stored.
- Strict allowlist for any URL the agent can read.
- Sanitized rendering of all model and web text.
- Output states it is screening, not a legal, tax or eligibility decision.

## 8. Test and evaluation strategy

- Unit: eligibility engine with table-driven cases at every tier boundary and date edge (including "deadline passed").
- Contract: OpenAPI schema snapshot; generated web types compile.
- Agent: replay-based tests with recorded Tavily/Claude fixtures; assertions on citations, conflict detection and failure messages; no live calls in CI.
- Live smoke: one manual run per change, recorded for the demo.
- Eval set: five synthetic Detroit households with expected program outcomes, checked against the facts table.

## 9. Mapping to judging criteria

| Criterion | Evidence in this design |
|---|---|
| Local impact | Detroit-specific programs, deadlines and offices, each sourced |
| It works | Deterministic core, replay mode, failure table, browser-run done check |
| Real Claude + Tavily | Visible tool calls, structured fact extraction, cited plan, cost panel |
| Originality | Conflict detection across sources; fact-first design; "deadline passed" handling |
| Usefulness | Checklist, call script, ICS reminders, next-step logic |

## 10. Decisions

Fact ids refer to `docs/research/property-tax-facts.md`. Resolved 2026-12-12 (see `docs/plan/prd.md` section 12); veto any of them.

1. Hosting: web on Vercel, API on Render, Cloud Run as fallback (X1 to X4).
2. Domain allowlist: `detroitmi.gov`, `waynecountymi.gov`, `waynemetro.org`, `uchcdetroit.org`, `michigan.gov` (State Tax Commission bulletins). Third-party sites (news, blogs, cash-buyer sites) are never allowed as fact sources.
3. Income and assets: exact numbers; no bands (PRD decision 1).
4. ICS generated server-side.
5. Tool set stays at five; `flag_conflict` stays separate so conflicts are visible events in the stream.
6. Date: real clock with an `AS_OF` override for the video and replay fixtures; the as-of date is in every response.
7. Product rules from research that the engine and prompts must enforce: no PAYS reduction percentage (R1), no solid waste dollar figure (R8), "cannot confirm" for households of 8 or more (R7), "ask the Board of Review" for late 2026 filing (R11), "call to confirm" for any 2027 date or status (H19, G4, R12).
8. Caps (plan step 2.6, placeholders until phase 3.12 measures a real run): 12 agent iterations, 150,000 tokens per plan, 6 plan requests per minute per client, `claude-opus-5-5` at `medium` effort. Prices: input $4, output $20, cache read $0.20 per million tokens (claude-api skill, cached 2026-09-25); cache-write and Tavily credit prices stay unset (cost reports "unknown") until step 3.1 verifies them.
