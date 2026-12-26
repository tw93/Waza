# Waza Agent Guide

This file is the canonical agent guide for the Waza repository. Claude Code and Codex both read it directly; there is no `CLAUDE.md`.

## Project

Waza is a skill collection for engineering workflows. The repository contains eight skills: `think`, `ui`, `check`, `hunt`, `write`, `learn`, `read`, and `health`.

## Repository Map

- `VERSION` - single source of truth for the lock-step version. Marketplace entries, `package.json`, and installer `WAZA_REF` defaults must agree with this file (codegen-enforced). Per-skill frontmatter carries no version field; the verifier rejects a stale `metadata.version`.
- `skills/RESOLVER.md` - trigger and routing table for the skill set.
- `rules/` - shared writing and behavior rules used by install and validation flows. `rules/durable-context.md` is the shared Durable Context Preflight preamble; codegen copies it into each referencing skill as `skills/<name>/references/durable-context.md` (direct installs get only the skill directory), and the six skills with optional memory context link to that skill-local copy.
- `.claude-plugin/marketplace.json` - **generated**. Edit `VERSION` or per-skill `SKILL.md` frontmatter and run `make regenerate`; never hand-edit.
- `.agents/plugins/marketplace.json` - **generated** Codex repo marketplace. Points Codex at `plugins/waza` for plugin installs; never hand-edit.
- `plugins/waza/` - **generated** Codex plugin tree. Mirrors `skills/` plus `plugins/waza/.codex-plugin/plugin.json` and `plugins/waza/plugin.json`; edit source files and run `make regenerate`.
- `packaging.allowlist` - default-deny list of paths that ship in `waza.zip`. New shippable assets must be added here explicitly; everything else is excluded.
- `.github/workflows/` - public test and release automation. `release.yml` runs `make test` before `make package` so the tagged commit is gated by the same suite as PRs.
- `scripts/build_metadata.py` - codegen for Claude and Codex marketplace metadata, README install URLs, Codex plugin mirror files, skill-local durable-context copies, and installer-script `WAZA_REF` defaults. Run via `make regenerate`; CI checks drift via `make verify-generated`.
- `scripts/verify_skills.py` - the only validator entrypoint; a driver over the check inventory in `scripts/skill_checks.py` (content, distribution, and routing checks). The facade's import list is the canonical inventory; do not re-enumerate it here.
- `scripts/package-skill.sh` + `scripts/packaging_filter.py` - build `dist/waza.zip` from `packaging.allowlist`.
- `scripts/setup-rule.sh` + `scripts/setup-statusline.sh` - public install helpers; `WAZA_REF` defaults are codegen-pinned to the current release tag.
- `Makefile` - smoke discovery and packaging entrypoints. Adding a `tests/test_<name>.sh` file is enough to create a `smoke-<name>` target automatically.
- `tests/test_*.sh` - one smoke per surface; sources `tests/test_helpers.sh` for tmpdir / repo-copy / stub-curl / instruction-file fixture factories. `tests/python/` holds the pytest unit layer (`make verify-unit`).

## Issue And Pull Request Maintenance

- Use the official GitHub CLI/API and [check triage guidance](skills/check/references/mode-triage.md) for issue/PR disposition and deduplication (check local/remote commits, PRs, worktrees, and active sessions before modifying an item; report deduplication evidence and owner first, verify an existing fix, and if another session owns ongoing work, report its verifiable ID/status and leave implementation there; preserve concurrent work on the current branch; record inaccessible history as a coverage gap).
- Public replies, closure, commits, pushes, merges, and releases require current-turn authorization (never historical requests or saved snapshots). Before changing user-visible interfaces, visual effects, interaction, parameters, or configuration defaults, present concrete before/after behavior and obtain explicit user confirmation; general fix or push authorization does not cover those changes. Pause and isolate unconfirmed WIP, and report already-pushed changes without independently reverting them.

## Health Changes

Each script's header states what it owns. Verify Health changes with `make verify-unit` plus the matching smoke (`tests/test_health.sh`, `tests/test_maintainability.sh`).

## Commands

```bash
make test             # verify-docs + verify-generated + verify-routing + verify-scripts + verify-unit + all smokes
make regenerate       # rewrite marketplace.json, README install URLs, plugin mirrors
make verify-generated # drift check used by CI; non-zero if regenerate would change anything
make package          # build dist/waza.zip from packaging.allowlist
```

Run `make test` before meaningful changes to skill behavior, packaging, scripts, marketplace metadata, or anything generated. After frontmatter or `VERSION` edits, run `make regenerate` and commit generated outputs together with source edits. `python3 scripts/check_guidance_budget.py` (in `make verify-docs`, with `--self-test`) freezes `AGENTS.md` and `evals/AGENTS.md` ceilings.

## Skill Design And Authoring

Before adding or rewriting a skill, rule, reference, or README section, read `docs/skill-design.md` (layering table, no-op test, catalog consolidation, outcome-first skeleton, README neutrality, and the adding/changing checklist). Hard invariants always in force:

- Eight skills is the hard cap; short verb names stay (`check`, `think`); never add a source-root `SKILL.md` (breaks `npx skills add` nested discovery).
- Descriptions stay <=250 chars with `Use when ...` and `Not for ...` (no CJK, no version field); chat output fields are plain Markdown in the user's language, never untagged fenced templates (`verify_skills.py` enforces both).

## Maintainability And Distribution Invariants

- Prefer generation over drift lint: `VERSION` and `skills/*/SKILL.md` frontmatter generate `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `plugins/waza/`, `package.json`, `skills/<name>/references/durable-context.md`, and installer `WAZA_REF` defaults (pinned to release tags; `WAZA_REF=main` is override-only).
- Keep executable logic in real importable `.py` files with `py_compile` coverage (no large heredocs in shell/Makefile), smoke tests in `tests/test_*.sh`, and runtime dependencies explicitly declared and smoke-tested.
- Shipped skill scripts (`skills/*/scripts/`) stay self-contained stdlib-only and run from arbitrary target projects: never import root `scripts/` (dev/CI-only, off `packaging.allowlist`). Mechanical copies across shipped auditors are pinned by `tests/python/test_auditor_alignment.py`.
- `setup-rule.sh` and `setup-statusline.sh` stage replacements into a sibling temp file cleaned by one `EXIT`/`INT`/`TERM` trap; keep both scripts and their per-guard tests in lock-step.
- Report-only launchers canonicalize every executable candidate (including reparse targets) and reject candidates inside the audited project before first execution.
- Distill lessons without provenance or snapshots: extract stable transferable rules into tracked public docs/skills/verifiers, collapse self-governing catalogs (`rules/anti-patterns.md`, `write-zh.md`) instead of appending, and account for modified/staged/untracked files in local checks.
- Codex marketplace entries resolve to `plugins/waza`, not repo root; mirror generation and verification filter `__pycache__`, `*.pyc`, `.pytest_cache`, `.ruff_cache`, `.mypy_cache`, and `.DS_Store`. Packaged skills resolve paths relative to the installed Waza directory, never home-directory caches.

## Verification

- Skill/marketplace/resolver changes: run `python3 scripts/verify_skills.py` and the matching smoke; for Codex plugin changes, also run an isolated install smoke (`CODEX_HOME=$(mktemp -d) codex plugin marketplace add <repo>` -> `codex plugin add waza@waza` -> `codex plugin list`).
- Packaging changes: run `make package` and inspect `dist/waza.zip`. Network-touching smokes honor `WAZA_SMOKE_OFFLINE=1` for hermetic runs.

## Commit And Release

Before cutting a release, drafting release notes, or uploading assets, read `docs/release.md` (full title/body template and release checklist). Always-on rules: `{type}: {description}` atomic commits (split >20 non-codegen files), lowercase `v{version}` tags, separate evidence layers (source/CI/metadata/package/assets/npm/runtime) before calling a release done, and after publishing add all six positive reactions (`+1`, `laugh`, `heart`, `hooray`, `rocket`, `eyes`) and **never** `-1` or `confused`.
