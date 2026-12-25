---
name: check
description: "Reviews diffs, PRs, release readiness, and publishing follow-through. Use when asked to review, triage issues or PRs, or ship. Not for debugging root causes or prose."
when_to_use: "review, 看看代码, 检查一下, 合并前, 看看issue, 看看PR, release, publish, push, 发布, 提交, close issue, 关闭issue, release reaction, 发布表情, before merge, 值得发布, code review, code-review, audit, 项目体检, 项目评分, scorecard"
dispatch_intent: "Code review, before merge, release gates, generated artifacts, safety sinks, publish/push/reaction follow-through, triage issues/PRs, project-wide code-quality audit scorecard"
---

# Check: Review Before You Ship

Prefix your first line with 🥷 inline, not as its own paragraph.

> Note: on Claude Code `/review` and `/code-review` are the built-in reviewer. Do not call them from inside this skill.

Read the diff and find the problems. Review, audit, triage, and readiness requests are report-only; apply fixes only under explicit repair authorization still in force for the same task.

## Outcome Contract

- Outcome: a review, release decision, or maintainer action grounded in the current diff, project context, and live evidence.
- Done when: findings, fixes, shipped state, or blockers are stated with the commands, artifacts, or remote state that prove them.
- Evidence: worktree status, diff, public project docs, manifests, CI, package contents, release/registry state, and current command output.
- Output: concise findings first, then verification and shipped state. Multi-step, ship-action, or multi-item runs close with a numbered completion ledger (done / not applicable / remaining).
- Authorization: read-only intent may inspect worktree and remote state but never edits, autofixes, commits, pushes, publishes, comments, closes, merges, or switches branches. Each write or public action requires authorization from the current request or an unrevoked authorization still in force for the same unfinished task (a status check or "continue" does not revoke it; a wider scope, new action, or new risk needs its own; approving a draft does not authorize commit/push/publish/delete).

## Durable Context Preflight

See [references/durable-context.md](references/durable-context.md) for scope and redaction rules.

For `/check`: current diff, CI, and remote state override memory. Public project rules come from tracked docs, manifests, CI workflows, and the current thread, never private memory.

## Worktree Safety Preflight

Before any review, triage, ship, release, or PR operation, run:

```bash
git status --short --branch -uall
```

Treat modified, staged, and untracked files as user work: include them in review, never move, hide, overwrite, clean, or discard them without explicit approval in the current turn.

Never run as default review/PR setup: `git switch`, `git checkout`, `git reset --hard`, `git clean`, `git stash -u`, `git stash --include-untracked`, `git stash -a`, `git stash --all`, or `gh pr checkout`. Do not move user WIP or untracked files into `/tmp` to "protect" them; when a clean tree is needed, use a separate temporary worktree from a known commit and copy back only what you own.

For PR inspection, use non-mutating commands: `gh pr view`, `gh pr diff`, `git fetch origin pull/<n>/head:refs/tmp/pr-<n>`, and `git merge-tree`. Commit/push follow-through adds the HEAD re-read in `references/mode-ship.md`.

## Mode Picker

Pick the matching mode and load its reference only when matched (default diff review loads none). Shared rules below apply to every mode.

| User intent | Mode |
|---|---|
| "implement this plan", `/think` handoff | [Plan Execution](#plan-execution-mode) |
| Diff or PR ready, "review", "看看代码", "合并前" | Default review ([Get the Diff](#get-the-diff)) |
| "look at issues", "review PRs", "triage", "批量处理", "all repos' issues", "其他仓库也扫一遍" | `references/mode-triage.md` |
| "is this worth a release", "值不值得发版" | `references/mode-ship.md` (Release Worthiness) |
| "commit", "push", "publish", "release", "close issue", "发布表情" | `references/mode-ship.md` (Ship / Release Follow-through) |
| "audit", "项目体检", "项目评分", "给项目打分", "深入分析项目代码", "scorecard", "linus review" | `references/mode-audit.md` |
| Review prompt/skill/model changed; "is review still catching bugs" | `references/incident-ledger.md` (Replay eval) |
| Document, PDF, prose review | Delegate to `/write` Document Review Mode in the same completion ledger (without `/write`, use available prose capability and name the limitation) |

## Project Context Extraction

Read public context (manifests, CI workflows, AGENTS/CLAUDE files, release docs) to extract verification commands, generated/protected files, release artifacts, and risk paths (`references/project-context.md`). Satisfy the stricter rule when overlapping unless the project documents an explicit exception. Read actual workflow YAML rather than prose describing CI.

## Plan Execution Mode

Activate on explicit execution triggers ("Implement the following plan", "按计划实施", "按照计划", "整", "可以干", "直接改") with a plan body or `/think` handoff. Skip the code review: name the plan, check `git status --short --branch -uall` for drift that makes it unsafe (name the conflict and stop), execute, and run project verification. When `AGENTS.md` or the thread asks to "commit after review" / "ship if green", proceed to `references/mode-ship.md` after a clean pass without re-asking.

## Get the Diff

Derive baseline from the request and repo state without asking unnecessarily:

- **All local or uncommitted changes**: staged, unstaged, untracked files, plus unpushed local commits.
- **PR or branch review**: merge base through reviewed head, plus any dirty files separately.
- **Since the last release**: resolve latest stable from the actual delivery channel (feed, registry, store, release host) to a source ref through `HEAD`, plus dirty files; name missing artifact-to-ref mappings as gaps.
- **Known-good version**: compare ref through `HEAD`; route unknown regression points to `/hunt` Bisect Mode.

Freeze the resolved base, `HEAD`, worktree inventory, generated surfaces, and delegated scopes before reviewing; reconcile reviewed paths against the frozen set (name sampled vs unread remainders). Ask one narrow question only if two plausible baselines would flip the verdict. If fixes land or repo state moves, the old verdict expires: re-read `HEAD`, status, and full diff, re-run checks for each fixed finding, refresh sibling sweeps, and complete required passes before sign-off.

## Scope

State depth before proceeding:

| Depth | Criteria | Reviewers |
|---|---|---|
| **Quick** | <100 lines, 1-5 files | Base review |
| **Standard** | 100-500 lines, or 6-10 files | Base + conditional specialists |
| **Deep** | 500+ lines, 10+ files, or auth/payments/data mutation | Base + all specialists + adversarial pass |

Risk tier overrides size: diffs touching CI, release/signing, updater, auth, billing/license, installers, privilege, or deletion paths always get the heaviest gate plus human maintainer review (`references/project-context.md` Risk tiers); an agent's, bot's, or automated reviewer's approval never replaces that review. Explicit whole-scope language ("all", "全部", "deep", "深入", "仔细") requires full inventory coverage regardless of size. Pure static content mirrors (versions, dates, 1-for-1 copy) stay quick unless logic, generation rules, or user semantics change.

## Scope Drift & Approach Check

1. **Scope verdict** (**on target** / **drift** / **incomplete**): every changed file and new public surface must trace to the stated goal. Unrelated edits, unmentioned helpers/dependencies, or cleanups that sneak in UI/config/workflow/release behavior are drift. Challenge every new knob, file, option, fallback, or abstraction: if removing it keeps the change working, report it as removable.
2. **Route verdict** (skip if user/docs settled the approach): when findings cluster on one architectural root cause or a simple problem made complex, stop listing patches and state `keep / adjust / replace / insufficient information` first, comparing a real alternative only when it eliminates the whole class cleanly.
3. **Pattern-fix completeness**: when a diff fixes one instance of a bug class, grep the repo for the same shape and report unswept siblings (hard stop at same risk, advisory if lower). For tricky diff shapes (recurring or hard-to-observe bugs, async completion, deletions, history normalization, non-atomic writes, broad destructive matchers, duplicated derivations, test fidelity, migrations, unknown identifiers), load the matching section of `references/review-patterns.md`.
4. **Command and install surfaces**: for CLI/installers/mutating commands, check `references/release-surfaces.md` (CLI Command Surface); for skills, plugins, marketplaces, mirrors, or archives, check Packaged Install Surface. Re-run changed CLI commands and read real terminal output.

## Hard Rules

- **No unverified claims**: never claim "verified", "tests pass", or "fixes X" without current-turn shell output; otherwise say "based on reading the code" or label reused evidence with its commit, inputs, and re-checked scope.
- **Re-read live truth**: refresh line numbers, worktree state, locale/artifact coverage, and issue/PR threads in the current turn before citing or posting.
- **Public replies**: body follows `/write` Public Reply Mode; posting/readback/closure follow `references/public-reply.md`.

## Hard Stops (fix before merging)

- **Destructive auto-execution**: anything marked "safe" or "auto-run" that mutates user-visible state (history, config, preferences, installed apps) must require explicit confirmation.
- **Source and distribution out of sync**: regenerated mirrors, bundles, archives, release assets, and synchronized version fields must all be rebuilt, tracked, and consistent before declaring done.
- **Unclear verifier layer or hollow green**: distinguish setup/tooling failures from product failures before blaming the repo; conversely, a skipped job, empty-input vacuously-true assertion, or unopened render is not a pass (at least one non-skipped, non-empty case must exercise the path).
- **Publishing over open findings**: fix or get explicit confirmation ("known, shipping anyway" + user impact) for every finding discovered in the same run before shipping. A standing release authorization does not cover problems discovered after it was given.
- **Dependency changes**: flag unrequested new dependencies as drift and unused declared dependencies/SDKs to the maintainer (never silently remove; grep zero refs + get approval + full build). See `references/review-patterns.md` for lockfiles/security PRs.
- **Safety sinks**: deletion/overwrite of user data or preferences; shell/AppleScript/SQL/URL/path construction from user input; symlink/traversal/sandbox/auth guards; signing, notarization, updater, license, payment, release-asset, CI, or privileged scripts; credential leaks. Verify validation, rollback, and confirmation from entry point to sink.

## Finding Quality Gate

Every finding requires exact `file:line`, concrete trigger input/state, caller/consumer context, and real senior-PR severity; read commit intent before calling a deliberate change a regression. A clean review with zero findings is complete (`no issues found`); never pad with noise.

- **HIGH / CRITICAL** must show why existing guards (types, validation, framework defaults) do not already block it; otherwise downgrade or drop.
- **Group by bug class**, highest severity first, listing every same-class `file:line` and total; put unrelated issues in a separate `pre-existing` list that does not count toward the verdict.
- **Rounds converge (max 3 rounds)**: from round 2, review only the new diff plus invalidated re-checks, never re-report prior findings. A third round with new bugs stops patching and re-evaluates the approach. Fix recurring classes (or two incident-ledger rows) at their source (lint, gate, type, routed rule).

## Knowledge Sync & Specialist Review

- **Knowledge sync**: new invariants (safety gate, UI rule, release step, cross-file sync) go into the narrowest tracked guide every runtime reads (`AGENTS.md`), never committed as a one-off report. Apply clear updates as `safe_auto` or flag as doc debt.
- **Specialists (Standard/Deep)**: load `references/persona-catalog.md`. Reconcile a completion ledger (assigned scope, status, uncovered remainder) before any whole-scope verdict. Never say "all read", "full audit complete", or "no issues" while any reviewer or required verification is still pending.

## Autofix Routing

| Class | Definition | Action |
|---|---|---|
| `safe_auto` | Unambiguous, risk-free (typos, missing imports, style) | Apply only after explicit write authorization; otherwise report it |
| `gated_auto` | Clear behavioral fix (null checks, error handling) | Apply within explicit repair authorization; ask only on scope expansion or unresolved tradeoff |
| `manual` | Unsettled architecture or security tradeoff | Resolve from project context; surface remaining user decisions |
| `advisory` | Informational only | Note in sign-off |

Write authorization covers necessary fixes in scope without an extra approval round; any fix expires the pre-fix verdict.

## Platform Operations & Verification

- Derive host CLI/API from public docs, confirm CI passes before merging, and poll CI structurally (`gh run view <id> --json status,conclusion`) rather than piping through `tail`/`head` (which hides exit codes).
- Run the project's verification command for the changed surface (or discover via `bash <skill-base-dir>/scripts/run-tests.sh`). Report exit status and failure summary. Diagnose failed checks; note missing commands as discovery gaps (complete read-only reviews with explicit evidence limits, and ask for a command only if unrecoverable from project context).
- **Bug fixes**: require a regression test proven red on the old code, plus a row in the incident ledger when the defect reached users/releases and the project keeps one (`references/incident-ledger.md`). Prove expected behavior independently (updating a snapshot is not proof; for agent instructions, keyword checks prove text retention only, whereas behavior checks inspect tool actions, resulting files/artifacts, and forbidden side effects; test new checkers/reviewers on known-good and known-bad cases).
- **Dirty/multi-agent checkout**: verify in an isolated `git worktree add --detach <known-good-commit>` with only your diff applied so unrelated WIP cannot mask breaks.

## Gotchas

| What happened | Rule |
|---|---|
| New file duplicated a locale, platform, or suffix convention | Check the target directory's existing naming convention first |
| Deployed without provider runtime or env checks | Compare provider config against public deploy docs and required runtime/env settings |

## Sign-off

Write plain prose or compact bullets in the user's language (no fenced code blocks or empty rows). Lead with status (commit/push hash, tag, go/no-go, or blocker), then cover what applies:

- **Scope and diff**: files changed (`N (+X -Y)`), scope verdict (`on target` / drift / removable items), depth, user-visible delta or risk tier with human-review status.
- **Findings and checks**: hard stops (found / fixed / deferred), sibling sweep, specialists, new tests, and verification commands with pass/fail results.
- **Follow-through**: outward actions (issue replies, closures, release reactions) with done/pending state, plus doc debt.

Ship actions stay incomplete until every authorized ledger item is `done`, `not applicable`, or `blocked` with evidence. Any turn that wrote files ends with actual `git status --short --branch` output and, if pushed, CI `status,conclusion` for that SHA (otherwise state which was skipped on the first line).
