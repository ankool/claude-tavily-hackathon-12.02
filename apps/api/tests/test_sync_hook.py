"""The sync hook (scripts/hooks/sync_check.py) must flag stale docs and never break a session."""

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "hooks" / "sync_check.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sync_check", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "docs" / "plan").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "run.sh").write_text("")
    (tmp_path / "CLAUDE.md").write_text("ok\n")
    return tmp_path


def test_flags_a_missing_file_but_not_an_existing_one(repo: Path) -> None:
    doc = repo / "docs" / "a.md"
    doc.write_text("See `docs/missing.md`, `scripts/run.sh` and `./scripts/run.sh`.\n")

    problems = load().broken_references(repo, doc)

    assert len(problems) == 1
    assert "docs/missing.md" in problems[0]


def test_ignores_code_fences_urls_placeholders_and_apps_paths(repo: Path) -> None:
    doc = repo / "docs" / "b.md"
    doc.write_text(
        "```\ndocs/in-a-fence.md\n```\n"
        "`https://example.com/docs/x.md` `docs/<name>.md` `docs/*.md` `apps/api/not-yet.py`\n"
        "`docs/skipped.md` <!-- sync-ignore -->\n"
    )

    assert load().broken_references(repo, doc) == []


def test_flags_a_stale_prd_claim(repo: Path) -> None:
    (repo / "docs" / "plan" / "prd.md").write_text("prd\n")
    (repo / "CLAUDE.md").write_text("The PRD is not written yet.\n")

    assert load().stale_claims(repo)


def test_stop_blocks_once_then_lets_go(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (repo / "docs" / "a.md").write_text("`docs/missing.md`\n")
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(repo))
    module = load()

    module.stop({})
    blocked = json.loads(capsys.readouterr().out)
    module.stop({"stop_hook_active": True})

    assert blocked["decision"] == "block"
    assert "docs/missing.md" in blocked["reason"]
    assert capsys.readouterr().out == ""


def test_post_adds_a_reminder_for_a_known_path(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(repo))
    target = repo / "docs" / "plan" / "prd.md"
    target.write_text("prd\n")

    load().post({"tool_input": {"file_path": str(target)}})
    context = json.loads(capsys.readouterr().out)["hookSpecificOutput"]["additionalContext"]

    assert "PRD changed" in context
