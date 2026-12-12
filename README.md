# claude-tavily-hackathon-12.02

A web app and API built on Claude and Tavily, held to customer-facing production standards.

## Status

Building the **Detroit Property Tax Relief Navigator**: a Detroit homeowner enters a few household facts and gets a cited, deadline-aware plan for tax relief programs.

The PRD is not written yet. Phase 1 starts from [docs/prompts/01-prd-kickoff.md](docs/prompts/01-prd-kickoff.md). Background: [docs/research/track-research-summary.md](docs/research/track-research-summary.md) (figures unverified).

## Setup

Needs `uv` and Node 22.

```bash
cp .env.example .env          # add your keys
(cd apps/api && uv sync)      # installs Python 3.14 if needed
./scripts/preflight.sh
(cd apps/api && uv run uvicorn app.main:app --reload)
```

Project rules are in [CLAUDE.md](CLAUDE.md) and [docs/standards.md](docs/standards.md).
