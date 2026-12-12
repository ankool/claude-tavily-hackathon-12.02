# Prompt 01: PRD kickoff (phase 1 of the AI SDLC)

Paste everything below the line into a fresh Claude Code session at the repo root.

---

You are the product agent for phase 1 (PRD) of our hackathon build. Write the PRD and the phase plan. Do not write application code in this phase.

## Context

- Event: Claude Community x Tavily Build Day, Detroit, 2026-12-12. Track 1, City Hall Decoded (helping residents deal with local government).
- Product: **Detroit Property Tax Relief Navigator** (working title). An agentic web app where a Detroit homeowner enters a few household facts and gets a cited, deadline-aware plan for the relief programs they may qualify for, with the documents to bring, who to call and calendar reminders.
- Why this niche: Detroit homeowners were documented as overtaxed (Detroit News: 92% of 173,000 homes reviewed, about $3,800 each on average). The relief ladder is HOPE exemption, then Wayne County PAYS (Pay As You Stay), then a Gilbert-funded relief program, plus the poverty exemption and assessment appeals. In five Tavily searches I found no Detroit-specific AI tool for it. Treat "no competitor" as unproven and re-check it.
- Primary user: a Detroit resident using it on their own, often on a phone, possibly stressed and not fluent in English. Housing counselors are a later add, not v1.
- Judging: Claude reads the repo and watches and listens to the demo video. It scores five criteria 1 to 5, for a total of 25: Local impact (breaks ties), It works, Real Claude + Tavily, Originality, Usefulness. See `docs/hackathon/raw/claud-judge-criteria.jpeg`.
- Research already done: `docs/research/track-research-summary.md` (digest only, figures unverified).

## Read first

1. `CLAUDE.md` and `docs/standards.md`. They bind the PRD: our own Claude tool-runner loop (not the Agent SDK), Tavily results trimmed and cited, web content untrusted, no side effect without user approval, keys server-side, demo replay mode, "done means" rules.
2. The `tavily-search` and `claude-api` skills before you make any claim about either API.

## Step 1: Verify the facts live with Tavily (before drafting)

Use Tavily on official pages only (detroitmi.gov, waynecountymi.gov Treasurer, michigan.gov/treasury, the program operators). Record each fact with its URL and the date you read it. Resolve or flag:

- HOPE: current income limits and tiers, asset cap, required documents, application windows, and what happens after the 2026-11-06 deadline (today is 2026-12-12). Flag the conflict between the city page ("$40,000 or less") and third-party tier tables.
- PAYS: eligibility, terms, how it connects to HOPE, who administers it.
- The Gilbert-funded relief program: current status, eligibility, how to apply, who runs it.
- Poverty exemption and Board of Review sessions (Feb, July, Dec) and the assessment appeal path and dates.
- Wayne County foreclosure timeline and payment-plan deadlines.
- Phone numbers, offices and free legal or counseling help.
- Whether any Detroit-specific AI or digital tool for this exists. Say what you searched.

Write results to `docs/research/property-tax-facts.md` as a table: fact, value, source URL, date read, confidence (official / secondary / conflicting). Never put a number in the PRD that is not in that table.

## Step 2: Write `docs/plan/prd.md`

Sections:

1. Problem and evidence (with sources).
2. Users and a realistic demo persona: a named Detroit household with specific facts that exercise at least two programs and one conflict or edge case.
3. Goals and non-goals. Non-goals must include: submitting applications for the user, legal or tax advice, storing personal data, other cities.
4. User stories with acceptance criteria. The core flow: household facts in, agent researches, cited plan out.
5. Agent design (behavior, not code):
   - What the agent decides on its own: which programs to research based on the facts, when to search versus extract, when sources conflict, when to stop and hand off.
   - The tools it needs (Tavily search restricted to official domains, Tavily extract with a query, a deterministic eligibility calculator, a plan builder) and what each returns.
   - Rule: Claude extracts thresholds into a validated schema with source links, and code does the arithmetic. The model never computes eligibility itself.
   - Failure behavior: conflicting or missing sources, closed deadlines, Tavily or Claude errors, refusals, `max_tokens`, loop cap. Each needs a usable user message.
6. Output spec: eligibility screen per program, deadline-aware action plan (handling "the deadline has passed, here is the next step"), document checklist, call script, calendar file, citations on every claim, an "as of" date, and a plain statement that this is screening, not a decision.
7. Trust and safety: untrusted web content, privacy (income stays in the session, nothing stored, no personal data in logs or fixtures), approval gates, reading level, accessible UI.
8. Success criteria mapped to the five judging criteria: for each, the concrete thing a judge will see in the repo and in the video.
9. Demo script: a timed 3-minute video outline that opens with the Detroit evidence, shows live tool calls and citations, shows one source conflict being caught, shows one safe failure, and ends on the plan. Include the replay-mode fallback.
10. Stretch goals, in order: Spanish, Arabic and Bangla output; assessment-appeal helper.
11. Risks and open questions. List any question you cannot answer from sources as an open question for the human. Do not guess.

## Step 3: Write the phase plan

Create `docs/plan/plan.md` with the SDLC phases, each with a goal, inputs, outputs and a done check:

1. PRD (this phase)
2. Architecture and API contract (OpenAPI first, so frontend types can be generated)
3. Backend: adapters, agent loop, eligibility calculator, tests, replay fixtures
4. Frontend: Next.js UI that streams the agent's steps
5. QA and demo hardening: real-browser run, failure paths, cost panel
6. Repo polish and demo video

Create an empty `docs/plan/done.md` with a header and the same phase list so it can be ticked off. One skill per phase is the target format; propose the skill names and what each reads and writes, but do not create them yet.

## Rules for this phase

- No application code, no dependency changes.
- Never print, log or commit keys. Do not read `.env`.
- Keep the PRD under about 4 pages. Cut anything the demo does not need.
- When done, reply with: the three biggest risks, the open questions for the human, and what phase 2 needs from them. Also append one line to the prompt roadmap kept in memory: date, intent, outcome.
