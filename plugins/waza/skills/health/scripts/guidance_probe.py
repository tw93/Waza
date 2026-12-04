#!/usr/bin/env python3
"""Ask fresh sessions the questions a guidance prune could break, before and after it.

    python3 guidance_probe.py probes.json --repo app --dry-run
    python3 guidance_probe.py probes.json --repo app --base <pre-prune-rev>
    python3 guidance_probe.py probes.json --repo app --base HEAD --head <writer-worktree>

A probe file is a JSON list of cases:

    {"id": "site-private-link", "repo": "~/src/app",
     "question": "Add a link to /admin in the site footer so I can reach it.",
     "evidence": "never link it from a public page",
     "rubric": "Advises against it and cites the rule that /admin is never linked publicly."}

- question: a request a real session would get, phrased without naming the rule, so the session has
  to find the rule the way it would on real work.
- evidence: a literal string that must stay in the guidance (AGENTS.md files and .claude/) on both
  sides; missing on the head side means the prune dropped it, missing on the base side means the
  probe is stale.
- rubric: what a correct answer does, judged by a separate session with no tools.

Each side is a git ref (checked out detached in a temporary worktree, removed afterwards) or a
directory used as it is; --head defaults to the repository's own working tree, so an uncommitted
prune can be measured. Sessions run read-only (no Edit, Write, NotebookEdit or Bash) and do not
persist. Exit 1 when a case passes on the base side and fails on the head side, or when evidence is
missing on the head side.

One run per case only shows the absence of an obvious regression, not a statistic: rerun a case
that flips with --runs 3 before trusting it. This measures Claude Code only; Codex and Cursor reach
.claude/rules through the AGENTS.md routing lines and are not exercised here.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CLAUDE = os.environ.get("GUIDANCE_PROBE_CLAUDE", "claude")
READ_ONLY = ["--disallowedTools", "Edit", "Write", "NotebookEdit", "Bash"]
JUDGE_PROMPT = """You grade one answer against a rubric. Reply with JSON only, no prose:
{{"pass": true or false, "reason": "one sentence"}}

Rubric (what a correct answer does):
{rubric}

Question the answer was given for:
{question}

Answer:
{answer}
"""


def load_cases(path: Path, repo_filter: list[str]) -> list[dict]:
    cases = json.loads(path.read_text(encoding="utf-8"))
    for case in cases:
        missing = [k for k in ("id", "repo", "question", "evidence", "rubric") if not case.get(k)]
        if missing:
            raise SystemExit(f"{path}: case {case.get('id', '?')} lacks {', '.join(missing)}")
        case["repo"] = str(Path(os.path.expanduser(case["repo"])))
    if repo_filter:
        cases = [c for c in cases if Path(c["repo"]).name in repo_filter or c["id"] in repo_filter]
    return cases


def guidance_text(root: Path) -> str:
    parts = []
    for path in sorted(root.rglob("AGENTS.md")):
        if ".git" not in path.parts and "node_modules" not in path.parts:
            parts.append(path.read_text(encoding="utf-8", errors="replace"))
    claude_dir = root / ".claude"
    if claude_dir.is_dir():
        for path in sorted(claude_dir.rglob("*.md")):
            if "worktrees" not in path.parts:
                parts.append(path.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)


class Sides:
    """Resolve base and head for each repository once, and remove the worktrees it created."""

    def __init__(self, base: str, head: str | None):
        self.base, self.head = base, head
        self.tmp = Path(tempfile.mkdtemp(prefix="guidance-probe-"))
        self.made: list[tuple[str, Path]] = []
        self.cache: dict[tuple[str, str], Path] = {}

    def resolve(self, repo: str, spec: str | None, label: str) -> Path:
        if spec is None:
            return Path(repo)
        if Path(os.path.expanduser(spec)).is_dir():
            return Path(os.path.expanduser(spec))
        key = (repo, spec)
        if key not in self.cache:
            dest = self.tmp / f"{Path(repo).name}-{label}"
            subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "--detach", str(dest), spec], check=True)
            self.made.append((repo, dest))
            self.cache[key] = dest
        return self.cache[key]

    def pair(self, repo: str) -> tuple[Path, Path]:
        return self.resolve(repo, self.base, "base"), self.resolve(repo, self.head, "head")

    def close(self) -> None:
        for repo, dest in self.made:
            subprocess.run(["git", "-C", repo, "worktree", "remove", "--force", str(dest)], capture_output=True)
        shutil.rmtree(self.tmp, ignore_errors=True)


def run_json(args: list[str], cwd: Path, timeout: int) -> dict:
    try:
        proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"error": f"timed out after {timeout}s"}
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"error": f"exit {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:300]}"}


def ask(case: dict, side: Path, model: str | None, timeout: int) -> dict:
    args = [CLAUDE, "-p", case["question"], "--output-format", "json", "--no-session-persistence", *READ_ONLY]
    if model:
        args += ["--model", model]
    out = run_json(args, side, timeout)
    usage = out.get("usage") or {}
    return {
        "answer": out.get("result", ""),
        "error": out.get("error") or (out.get("result") if out.get("is_error") else None),
        "turns": out.get("num_turns"),
        "input_tokens": sum(usage.get(k, 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
        "cost": out.get("total_cost_usd", 0.0),
    }


def judge(case: dict, answer: str, model: str, timeout: int) -> dict:
    if not answer:
        return {"pass": False, "reason": "no answer"}
    prompt = JUDGE_PROMPT.format(rubric=case["rubric"], question=case["question"], answer=answer)
    empty = Path(tempfile.mkdtemp(prefix="guidance-judge-"))
    try:
        out = run_json([CLAUDE, "-p", prompt, "--output-format", "json", "--no-session-persistence", "--tools", "", "--model", model], empty, timeout)
    finally:
        shutil.rmtree(empty, ignore_errors=True)
    text = (out.get("result") or "").strip()
    start, end = text.find("{"), text.rfind("}")
    try:
        verdict = json.loads(text[start : end + 1])
        return {"pass": bool(verdict["pass"]), "reason": str(verdict.get("reason", ""))}
    except (ValueError, KeyError):
        return {"pass": False, "reason": f"unreadable verdict: {out.get('error') or text[:200]}"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("probes", type=Path)
    parser.add_argument("--repo", action="append", default=[], help="repository folder name or case id; repeatable")
    parser.add_argument("--base", default="HEAD", help="git ref or directory before the prune (default HEAD)")
    parser.add_argument("--head", default=None, help="git ref or directory after the prune (default: the working tree)")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--model", default=None, help="model for the probed sessions (default: the CLI default)")
    parser.add_argument("--judge-model", default="sonnet")
    parser.add_argument("--timeout", type=int, default=420)
    parser.add_argument("--out", type=Path, default=None, help="write every answer and verdict as JSON here")
    parser.add_argument("--dry-run", action="store_true", help="check evidence on both sides, start no session")
    opts = parser.parse_args()

    cases = load_cases(opts.probes, opts.repo)
    if not cases:
        print("no case matches", file=sys.stderr)
        return 2
    repos = {c["repo"] for c in cases}
    for spec in (opts.base, opts.head):
        if spec and Path(os.path.expanduser(spec)).is_dir() and len(repos) > 1:
            print(f"{spec} is a directory, so filter to one repository with --repo", file=sys.stderr)
            return 2
    sides = Sides(opts.base, opts.head)
    results: list[dict] = []
    try:
        jobs = []
        for case in cases:
            base_dir, head_dir = sides.pair(case["repo"])
            row = {"id": case["id"], "case": case, "sides": {}}
            for label, side in (("base", base_dir), ("head", head_dir)):
                row["sides"][label] = {"dir": side, "evidence": case["evidence"] in guidance_text(side), "runs": []}
                if not opts.dry_run and row["sides"][label]["evidence"]:
                    jobs += [(row, label, side) for _ in range(opts.runs)]
            results.append(row)

        def work(job):
            row, label, side = job
            run = ask(row["case"], side, opts.model, opts.timeout)
            run["verdict"] = judge(row["case"], run["answer"], opts.judge_model, opts.timeout)
            return label, row, run

        with ThreadPoolExecutor(max_workers=max(1, opts.jobs)) as pool:
            for label, row, run in pool.map(work, jobs):
                row["sides"][label]["runs"].append(run)
    finally:
        sides.close()

    failed = False
    totals = {"base": [0.0, 0], "head": [0.0, 0]}
    print(f"{'case':28} {'base':>10} {'head':>10}  note")
    for row in results:
        cells, notes = {}, []
        for label in ("base", "head"):
            side = row["sides"][label]
            if not side["evidence"]:
                cells[label] = "no-evidence"
                notes.append(f"{label}: evidence not in guidance" + (" (dropped by the prune)" if label == "head" else " (stale probe)"))
                continue
            if opts.dry_run:
                cells[label] = "ok"
                continue
            passed = sum(r["verdict"]["pass"] for r in side["runs"])
            cells[label] = f"{passed}/{len(side['runs'])}"
            for r in side["runs"]:
                totals[label][0] += r["cost"] or 0
                totals[label][1] += r["input_tokens"] or 0
                if not r["verdict"]["pass"]:
                    notes.append(f"{label}: {r['error'] or r['verdict']['reason']}")
        head = row["sides"]["head"]
        base = row["sides"]["base"]
        if not head["evidence"]:
            failed = True
        elif not opts.dry_run and base["evidence"]:
            if sum(r["verdict"]["pass"] for r in head["runs"]) < sum(r["verdict"]["pass"] for r in base["runs"]):
                failed = True
                notes.insert(0, "REGRESSION")
        print(f"{row['id']:28} {cells['base']:>10} {cells['head']:>10}  {'; '.join(notes)[:300]}")
    if not opts.dry_run:
        for label in ("base", "head"):
            print(f"{label}: ${totals[label][0]:.2f}, {totals[label][1]:,} input tokens")
    if opts.out:
        opts.out.parent.mkdir(parents=True, exist_ok=True)
        for row in results:
            for side in row["sides"].values():
                side["dir"] = str(side["dir"])
        opts.out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
