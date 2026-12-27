import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "skills" / "health" / "scripts" / "guidance_budget.py"

RULE = '---\npaths:\n  - "src/**"\n---\n\n# Source\n\n- Never write outside src/.\n'


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        check=True,
        capture_output=True,
    )


def make_project(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "scripts").mkdir(parents=True)
    (repo / "src").mkdir()
    (repo / ".claude" / "rules").mkdir(parents=True)
    (repo / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
    (repo / ".claude" / "rules" / "source.md").write_text(RULE, encoding="utf-8")
    (repo / "AGENTS.md").write_text("# Guide\n\n- `.claude/rules/source.md`: read before editing src/.\n", encoding="utf-8")
    shutil.copy(TEMPLATE, repo / "scripts" / "check_guidance_budget.py")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    return repo


def run(repo: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-I", str(repo / "scripts" / "check_guidance_budget.py"), *extra],
        capture_output=True,
        text=True,
        check=False,
    )


def set_ceiling(repo: Path) -> None:
    gate = repo / "scripts" / "check_guidance_budget.py"
    size = len((repo / "AGENTS.md").read_text(encoding="utf-8"))
    text = gate.read_text(encoding="utf-8").replace("CEILINGS: dict[str, int] = {}", f'CEILINGS: dict[str, int] = {{"AGENTS.md": {size}}}')
    gate.write_text(text, encoding="utf-8")


def test_fresh_copy_names_the_ceiling_to_record(tmp_path):
    repo = make_project(tmp_path)
    result = run(repo)
    assert result.returncode == 1
    size = len((repo / "AGENTS.md").read_text(encoding="utf-8"))
    assert f'add "AGENTS.md": {size} to CEILINGS' in result.stdout


def test_recorded_ceiling_passes_and_self_test_catches_each_defect(tmp_path):
    repo = make_project(tmp_path)
    set_ceiling(repo)
    assert run(repo).stdout.strip() == "guidance-budget-ok"
    result = run(repo, "--self-test")
    assert result.returncode == 0, result.stdout
    assert "caught by their own check" in result.stdout


def test_growth_dead_glob_and_unrouted_rule_fail(tmp_path):
    repo = make_project(tmp_path)
    set_ceiling(repo)
    with open(repo / "AGENTS.md", "a", encoding="utf-8") as f:
        f.write("- one more line\n")
    (repo / ".claude" / "rules" / "dead.md").write_text('---\npaths:\n  - "gone/**"\n---\nx\n', encoding="utf-8")
    git(repo, "add", ".")
    result = run(repo)
    assert result.returncode == 1
    assert "grew past its ceiling" in result.stdout
    assert "paths glob 'gone/**' matches no tracked file" in result.stdout
    assert ".claude/rules/dead.md: not named in AGENTS.md" in result.stdout


def test_apfs_collision_and_cumulative_overlap_fail(tmp_path):
    repo = make_project(tmp_path)
    set_ceiling(repo)
    (repo / ".claude" / "rules" / "agents.md").write_text(RULE, encoding="utf-8")
    (repo / ".claude" / "rules" / "big-a.md").write_text(RULE + ("a" * 71_000) + "\n", encoding="utf-8")
    (repo / ".claude" / "rules" / "big-b.md").write_text(RULE + ("b" * 71_000) + "\n", encoding="utf-8")
    with open(repo / "AGENTS.md", "a", encoding="utf-8") as f:
        f.write("- `.claude/rules/agents.md`\n- `.claude/rules/big-a.md`\n- `.claude/rules/big-b.md`\n")
    git(repo, "add", ".")
    result = run(repo)
    assert result.returncode == 1
    assert "collides case-insensitively with AGENTS.md/CLAUDE.md" in result.stdout
    assert "over cumulative cap" in result.stdout


def test_nested_agents_requires_ceiling_and_two_hop_reference_passes(tmp_path):
    repo = make_project(tmp_path)
    (repo / "site").mkdir()
    (repo / "site" / "AGENTS.md").write_text("# Site Guide\n", encoding="utf-8")
    (repo / ".claude" / "references").mkdir(parents=True)
    (repo / ".claude" / "references" / "source-details.md").write_text("# Details\n", encoding="utf-8")
    with open(repo / ".claude" / "rules" / "source.md", "a", encoding="utf-8") as f:
        f.write("- History in `.claude/references/source-details.md`.\n")
    set_ceiling(repo)
    git(repo, "add", ".")

    missing_nested = run(repo)
    assert missing_nested.returncode == 1
    assert 'add "site/AGENTS.md": 13 to CEILINGS' in missing_nested.stdout

    gate = repo / "scripts" / "check_guidance_budget.py"
    gate.write_text(
        gate.read_text(encoding="utf-8").replace(
            'CEILINGS: dict[str, int] = {',
            'CEILINGS: dict[str, int] = {"site/AGENTS.md": 13, ',
        ),
        encoding="utf-8",
    )
    ok = run(repo)
    assert ok.returncode == 0, ok.stdout
    assert ok.stdout.strip() == "guidance-budget-ok"

    (repo / ".claude" / "references" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
    orphan = run(repo)
    assert orphan.returncode == 1
    assert ".claude/references/orphan.md: not reachable from AGENTS.md" in orphan.stdout
