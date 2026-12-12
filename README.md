# claude-tavily-hackathon-12.02

A web app and API built on Claude and Tavily, held to customer-facing production standards.

## Setup

Needs `uv` and Node 22.

```bash
cp .env.example .env          # add your keys
(cd apps/api && uv sync)      # installs Python 3.14 if needed
./scripts/preflight.sh
(cd apps/api && uv run uvicorn app.main:app --reload)
```

Project rules are in [CLAUDE.md](CLAUDE.md) and [docs/standards.md](docs/standards.md).
