#!/usr/bin/env python3
"""Claude Code hook that keeps docs, Claude assets and app code in sync.

Modes (first argument), wired in .claude/settings.json:
  post  PostToolUse on Write|Edit. Never blocks. Adds a short reminder of which other
        files may need the same change, plus any broken references in the edited doc.
  stop  Stop. Blocks once if a doc references a repo file that does not exist, or says the
        PRD is unwritten when it exists. Does not block a second time in a row.

Reads the hook JSON on stdin. Standard library only. Never reads .env.
Add `<!-- sync-ignore -->` to a line to skip reference checks on it.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT_FILES = {"CLAUDE.md", "README.md", ".mcp.json", ".env.example"}
CHECKED_PREFIXES = ("docs/", "scripts/", ".claude/")
SCAN_GLOBS = ("CLAUDE.md", "README.md", "docs/**/*.md")
BACKTICK = re.compile(r"`([^`\n]+)`")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")

# (path prefix, reminder). First matching rules all fire; keep each to one line.
REMINDERS: list[tuple[str, str]] = [
    ("apps/api/app/api/", "API contract changed? Update docs/hld.md section 3.2 and regenerate the web types."),
    ("docs/api/openapi.json", "Generated file: do not edit by hand. Regenerate: uv run --project apps/api python scripts/export_openapi.py."),
    ("apps/api/app/config.py", "Config changed? Update .env.example and docs/hld.md section 6; keep caps in sync with docs/plan/plan.md step 2.6."),
    ("apps/api/app/agent/","Agent behavior changed? Check docs/plan/prd.md sections 5-6 and docs/hld.md section 4."),
    ("apps/api/app/domain/", "Eligibility or plan rules changed? Check docs/research/property-tax-facts.md, docs/plan/prd.md sections 5-6 and the tests."),
    ("apps/api/app/integrations/", "Vendor adapter changed? Check docs/standards.md (integrations) still holds."),
    ("apps/web/", "UI changed? Check docs/plan/prd.md sections 4, 6 and 9 (demo script)."),
    ("docs/plan/prd.md", "PRD changed? Check docs/hld.md, docs/plan/plan.md and the numbers against docs/research/property-tax-facts.md."),
    ("docs/hld.md", "HLD changed? Check docs/plan/prd.md decisions and docs/plan/plan.md phase outputs."),
    ("docs/research/property-tax-facts.md", "Facts changed? Re-check docs/plan/prd.md numbers and the product rules in docs/hld.md section 10."),
    ("docs/plan/plan.md", "Plan changed? Mirror phase names in docs/plan/done.md."),
    ("docs/plan/done.md", "Phase status changed? Append a line to the prompt roadmap in memory."),
    ("docs/prompts/", "Prompt changed or added? Log it in the prompt roadmap in memory and keep paths in docs/plan/plan.md current."),
    ("docs/standards.md", "Standards changed? Check CLAUDE.md 'rules most easily broken' and docs/hld.md."),
    ("CLAUDE.md", "CLAUDE.md changed? Check docs/standards.md and README.md do not contradict it."),
    (".claude/settings.json", "Hook or permission change? Update the 'Keeping things in sync' section of CLAUDE.md."),
    ("scripts/hooks/", "Hook script changed? Run apps/api/tests/test_sync_hook.py and pipe-test it: echo '{}' | python3 scripts/hooks/sync_check.py stop."),
]


def project_root(payload: dict) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()).resolve()


def doc_files(root: Path) -> list[Path]:
    seen: dict[Path, None] = {}
    for pattern in SCAN_GLOBS:
        for path in root.glob(pattern):
            if path.is_file() and ".claude/skills" not in path.as_posix():
                seen[path] = None
    return sorted(seen)


def candidate_paths(line: str) -> list[str]:
    spans = BACKTICK.findall(line) + MD_LINK.findall(line)
    out = []
    for span in spans:
        token = span.strip().split("#", 1)[0].rstrip(".,;:)")
        if not token or re.search(r"[\s*<>{}$|:]", token) or token.startswith(("http", "mailto")):
            continue
        out.append(token)
    return out


def should_check(token: str) -> bool:
    return token in ROOT_FILES or token.startswith(CHECKED_PREFIXES)


def broken_references(root: Path, doc: Path) -> list[str]:
    problems = []
    in_fence = False
    for number, line in enumerate(doc.read_text(errors="replace").splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or "sync-ignore" in line:
            continue
        for token in candidate_paths(line):
            relative = token.startswith(("./", "../"))
            if not relative and not should_check(token):
                continue
            # "./x" may be written relative to the doc or to the repo root (as in run commands).
            targets = [doc.parent / token, root / token] if relative else [root / token]
            if not any(target.exists() for target in targets):
                problems.append(f"{doc.relative_to(root)}:{number} references `{token}`, which does not exist")
    return problems


def stale_claims(root: Path) -> list[str]:
    claude_md = root / "CLAUDE.md"
    if (root / "docs/plan/prd.md").exists() and claude_md.exists():
        if "not written yet" in claude_md.read_text(errors="replace"):
            return ["CLAUDE.md says the PRD is not written, but docs/plan/prd.md exists"]
    return []


def reminders_for(root: Path, file_path: str) -> list[str]:
    try:
        relative = Path(file_path).resolve().relative_to(root).as_posix()
    except ValueError:
        return []
    return [text for prefix, text in REMINDERS if relative == prefix or relative.startswith(prefix)]


def post(payload: dict) -> None:
    root = project_root(payload)
    file_path = (payload.get("tool_input") or {}).get("file_path") or ""
    if not file_path:
        return
    notes = reminders_for(root, file_path)
    path = Path(file_path)
    if path.suffix == ".md" and path.exists() and root in path.resolve().parents:
        notes += broken_references(root, path.resolve())
    if notes:
        text = "Sync check: " + " | ".join(notes)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}))


def stop(payload: dict) -> None:
    if payload.get("stop_hook_active"):
        return
    root = project_root(payload)
    problems = stale_claims(root)
    for doc in doc_files(root):
        problems += broken_references(root, doc)
    if problems:
        reason = "Docs are out of sync. Fix these before finishing:\n- " + "\n- ".join(problems[:20])
        print(json.dumps({"decision": "block", "reason": reason}))


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}
    if mode == "post":
        post(payload)
    elif mode == "stop":
        stop(payload)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # A sync check must never break a session.
        print(f"sync_check error: {exc}", file=sys.stderr)
        sys.exit(0)
