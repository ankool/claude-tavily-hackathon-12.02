# Engineering standards

## Integrations

- One adapter module per vendor (`apps/api/app/integrations/claude.py`, `tavily.py`). Nothing else imports a vendor SDK.
- Every outbound call has a timeout, bounded retries and a typed error. The Anthropic SDK already retries twice, so don't wrap it in another retry loop.
- Log one structured line per call: request id, vendor, operation, latency, outcome, tokens or credits.
- Config comes from the environment, validated with `pydantic-settings` at startup. A missing key stops the boot with a clear message.
- Demo safety: record real responses as fixtures and support a replay mode. The UI must say when it is replaying.

## Claude

- Model from `CLAUDE_MODEL`, default `claude-opus-5-5`. Use a cheaper model only after measuring, and only if the team decides to.
- Set `output_config.effort` explicitly (the default on Opus 5.5 is `medium`). Omit `thinking`; it can't be disabled on this model.
- Don't force tools with `tool_choice`. Use `auto`, `strict: true` on tools, and say in the prompt when to use each.
- Stream to the UI. Cap the tool loop with `max_iterations`.
- Check `stop_reason`: `end_turn`, `max_tokens`, `refusal` and `pause_turn` each need their own handling.
- Enable server-side refusal fallbacks (`betas: ["server-side-fallback-2026-07-01"]`, `fallbacks: "default"`).

## Context

- System prompt and tool list are frozen and deterministically ordered, with a cache breakpoint. Timestamps, user ids and request data go after it.
- Verify caching: `cache_read_input_tokens` must be above zero on the second turn.
- Trim Tavily results before they reach the model: few results, no raw page content by default, `extract` with a query when a page is needed, and a hard cap on tool result size.
- Keep the source URL with every passage so answers can cite it.
- For long sessions use server-side context editing or compaction. Never edit or delete earlier turns in our own code: Opus 5.5 ties its thinking blocks to the exact history.

## Tokens and cost

- Record `input_tokens`, `output_tokens`, `cache_read_input_tokens` and `cache_creation_input_tokens` for every call, and convert to dollars from one price table in config.
- Per-session token budget and per-user rate limit, enforced in the API. Tell the user when a limit is hit.
- Use `count_tokens` before sending large or user-supplied documents.
- Record Tavily credits per call, and use `basic` search depth unless the quality difference is worth the extra credit.
- Show cost, latency and cache hit rate in a debug panel. It is demo material.

## Security

- Validate every API input. Limit request size.
- Treat search and page content as untrusted: pass it only as tool results, and require user approval for anything that writes, sends or spends.
- Render model and web text as text or sanitized Markdown, and allow only `http(s)` links.
- No secrets or personal data in logs or fixtures.

## Done means

- Type check and tests pass.
- The demo path was run in a real browser after the last change.
- A failed Tavily call and a failed Claude call both show a usable message.
