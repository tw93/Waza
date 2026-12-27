"""Regression tests for distilled prune/context checks in check_agent_context.py."""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "skills" / "health" / "scripts" / "check_agent_context.py"


def run_context(project: Path, home: Path, mode: str = "summary") -> str:
    env = dict(os.environ, HOME=str(home))
    res = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(project), mode],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout


def test_rule_truncation_cap_and_apfs_case_collision_warn(tmp_path: Path):
    project = tmp_path / "proj"
    home = tmp_path / "home"
    (project / ".claude" / "rules").mkdir(parents=True)
    (project / "src").mkdir()
    (project / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    (project / "AGENTS.md").write_text("# Guide\n\nRun pytest.\n", encoding="utf-8")
    home.mkdir()

    fm = '---\npaths:\n  - "src/**"\n---\n'
    (project / ".claude" / "rules" / "agents.md").write_text(fm + "rule\n", encoding="utf-8")
    (project / ".claude" / "rules" / "part-a.md").write_text(fm + ("a" * 71_000), encoding="utf-8")
    (project / ".claude" / "rules" / "part-b.md").write_text(fm + ("b" * 71_000), encoding="utf-8")

    out = run_context(project, home)
    assert "claude_status: WARN" in out
    assert "path_context_status: WARN" in out
    assert "case_collision_rule_files: 1" in out
    assert "rule stems collide case-insensitively with AGENTS.md/CLAUDE.md" in out
    assert "exceeds 140000-char cumulative truncation cap: src/app.py" in out


def test_skill_hygiene_flags_oversized_description_and_junk_directory(tmp_path: Path):
    project = tmp_path / "proj"
    home = tmp_path / "home"
    project.mkdir()
    (project / "AGENTS.md").write_text("# Guide\n", encoding="utf-8")
    verbose_skill = home / ".claude" / "skills" / "verbose"
    verbose_skill.mkdir(parents=True)
    (verbose_skill / "SKILL.md").write_text(
        "---\nname: verbose\n"
        f"description: {'x' * 260}\n"
        "---\nBody.\n",
        encoding="utf-8",
    )
    (home / ".cursor" / "skills" / "not-a-skill").mkdir(parents=True)
    (home / ".cursor" / "skills" / "not-a-skill" / "notes.txt").write_text("hi\n", encoding="utf-8")

    out = run_context(project, home)
    assert "=== SKILL HYGIENE ===" in out
    assert "skill_hygiene_status: WARN" in out
    assert "oversized_skill_descriptions: 1" in out
    assert "~/.claude/skills/verbose/SKILL.md chars=260" in out
    assert "non_skill_directories: 1" in out
    assert "~/.cursor/skills/not-a-skill" in out


def test_memory_index_hygiene_detects_duplicates_and_line_cap_without_leaking_text(tmp_path: Path):
    project = tmp_path / "proj"
    home = tmp_path / "home"
    project.mkdir()
    shared_rule = "- Never rewrite history reachable from a published release tag."
    (project / "AGENTS.md").write_text(f"# Guide\n\n{shared_rule}\n", encoding="utf-8")

    project_key = re.sub(r"[/_]", "-", str(project)).lstrip("-")
    mem_dir = home / ".claude" / "projects" / f"-{project_key}" / "memory"
    mem_dir.mkdir(parents=True)
    secret_marker = "PRIVATE-MEMORY-SECRET-DO-NOT-PRINT-9912"
    lines = [f"# Memory\n", f"{shared_rule}\n", f"- {secret_marker}\n"] + [
        f"- note {i}\n" for i in range(205)
    ]
    (mem_dir / "MEMORY.md").write_text("".join(lines), encoding="utf-8")

    out = run_context(project, home)
    assert "=== MEMORY INDEX HYGIENE ===" in out
    assert "memory_index_status: WARN" in out
    assert "memory_index_over_200_line_cap: yes" in out
    assert "memory_index_duplicate_instruction_lines: 1" in out
    assert secret_marker not in out
