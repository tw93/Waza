# Prune Mode

Load when the user asks to slim, prune, or trim agent guidance: global rules, user or project skills, `AGENTS.md` / `CLAUDE.md`, path-scoped rules, the memory index. The target is less context in every session with no lost constraint and no lost capability. When those pull apart, the order is: constraint kept > right layer > fewer words. Most bloat is guidance loaded at the wrong time, not guidance that should not exist.

## Outcome

- A ledger with one row per passage or group of lines: `file:line`, action (`fix`, `delete`, `move`, `edit`, `keep`), destination for a move, and the reason. Unverifiable usage, untestable behavior, and out-of-scope surfaces go in a separate gaps list.
- Always-loaded size before, and the estimate after, from the collector's `STARTUP CONTEXT ESTIMATE` (`local_agents_*`, `local_claude_*`, `rules_*`, `skill_desc_*`) and `PATH-SCOPED CONTEXT`, plus the memory index. In a project prune, `global:` rules and machine-wide skills are reported once as out of scope, not as ledger rows.
- Report-only until the user confirms the ledger. The repair phase applies only confirmed rows and ends with the checks under Moving and verifying.

## Inventory

- Separate what loads every session from what loads on demand. A file that is always present costs more than a larger one that loads rarely.
- Judge skill usage from real invocation records, never a name grep: the injected skill list contains every name. Freshly installed with zero calls is not unused. No records is a gap, not evidence.

## Decide each passage

- `fix` comes first and carries the least risk: a reference to a file, command, or option that no longer exists, two passages that contradict, a line that calls itself obsolete, a tool usage the vendor has changed. Check against current code and official docs, not memory.
- `delete` when removing it would not change behavior: defaults a capable model follows anyway (read before editing, run the tests, handle edge cases). A descriptive line often carries a constraint inside it ("never writes into `~/.config`", "uploads no user content", "stays silent on failure"); the description can go, the clause stays, because the code shows what it does, not what it must never do. A paragraph is judged clause by clause: keeping one trap from it does not license dropping the licensing or safety clause beside it.
- A rule that limits what the agent may touch or bundle is not a default, however generic it reads: files outside the repository need the change shown and confirmed first, and a user-visible change (UI, config field, default, permission) does not ride inside a cleanup patch. When unsure, keep it, or compare a clean session without the guidance. A one-step quiz proves knowledge, not retention over a long session, and a probe the task never triggers is no evidence.
- `keep` what the model cannot guess: user preferences, rejected approaches and why, product tradeoffs, machine and environment facts, and silent traps (exit 0 with an empty or wrong result, or expected behavior that looks like a failure, such as a first build that takes ten minutes). A loud trap with a clear error needs no always-on rule; at most a fix hint where the error surfaces.
- One-way doors are never compressed: deleting or moving user data, money, publishing, privilege, rewriting pushed history. Move them whole with the wording untouched, or keep them.
- Keep the cause, drop the story. "Because this loses data" stays; incident narrative, dates, and the size of the source artifact go. A dated maintainer mark (`(maintainer 2026-11-08)`) or a decision id (`D281`) is the authority a rule rests on, not story, and stays. A one-off report, scorecard, or diagnostic snapshot is evidence: extract the stable rule, then drop the report.

## Decide placement

| Content | Layer |
|---|---|
| Hard constraint across projects | global rules |
| Reusable workflow that needs judgment or follow-up | skill |
| Project commands, paths, release steps | project guide |
| Same input, same output: lookup, status, validation | script or hook |

- A lower layer restating a higher one is a `delete` only for the runtimes that load that higher layer; a project rule that repeats a global one stays when Cursor or another runtime that never reads the global file works in the project. One fact stored in several files is generated from one source or kept once.
- A sentence that also appears on a published surface (a site page, README, package listing, generated copy of the skill) is user-facing copy, not guidance: grep the whole tree, generated mirrors included, and leave its wording to the user.
- Keep one project guide (the Claude Code load rules are in `SKILL.md` under instruction drift); when Claude-only lines are needed, a `CLAUDE.md` that starts with `@AGENTS.md`. This is version-dependent: confirm with the load probe below.
- The root keeps what a conversation can trigger without reading any file (commit, publish, reply, delete), because a path rule loads only when a matching file is read. For a release, the red lines and the entry point stay at the root and the parameters travel with the scripts.
- A move needs a destination that loads on its own: a path rule, or a nested `AGENTS.md`, which Claude Code (without a root `CLAUDE.md`), Codex, and Cursor read when they work in that folder. A file under `docs/` loads only when an agent opens it, so moving guidance there leaves a root line that names when to read it.
- That line names the condition or task in progress ("when fixing a defect that reached a tagged release, add an incident row; details in ...", "before changing sync or a release"), never just a topic noun ("Incidents: see ...", "decisions carried over"): a reader who does not know a rule applies to the current action never opens a file named only by topic. A must-follow rule whose trigger condition cannot be named stays at the root.
- Before compressing a guardrail to "see `X.md`" on the assumption that a hook injects `X.md`, read the hook's actual matcher regex and check which runtimes execute it. A hook that fires only on history-rewriting git commands does not protect ordinary commits, and hookless runtimes never receive it; keep un-hooked half-sentence guardrails in the active guide.
- `.claude/rules` with `paths:` reach Claude Code only. When Codex, Cursor, or another runtime that reads `AGENTS.md` is in use, a must-follow rule stays in the root `AGENTS.md` or a nested `AGENTS.md`, and a nested guide inside a deployed or packaged folder ships with it.
- A skill body carries what every run needs. Mutually exclusive modes and detail only some runs need move to `references/`, reached from a line that names the trigger. A description says what, when, and `Not for`; synonym lists and multilingual triggers stay out of it, since every session pays for it.

## Rewrite what stays

- Target over route: the outcome, what counts as done, the evidence, the output. A step is route when removing it lets the model reach the same result another way; keep it when the order is the constraint (verify before publish, confirm before delete).
- A quality restated three times collapses into one leading word the model already thinks with.
- Name the smell with a NO/OK pair instead of stating a `be X` goal. A new catalog row folds into the principle it instantiates; one name per concept.
- A text instruction of the form "read X before doing Y" is followed unreliably; it becomes a hook that injects X when Y happens. Injected context can arrive with the tool result, so an irreversible action is refused on its first attempt with the rule as the reason.

## Moving and verifying

- Move before compress. Rewriting is where constraints get lost while every mechanical gate stays green; a whole-line move keeps the wording.
- After the repair, run `python3 <skill-base-dir>/scripts/check_moved_lines.py <base-rev>` from the project root (`--include GLOB` for a destination outside the default instruction paths). Every missing line must match a confirmed `delete` or `edit` row.
- Re-run the collector: `path_rules_matching_nothing` must be 0, `max_effective_path_chars` must stay below 140,000 (Claude Code silently truncates rule injection near 150,000 chars, even when split across overlapping rules), and every module, model, service, script, or test file explicitly named inside a newly created or split `.claude/rules/*.md` file must be matched by that rule's `paths:` globs against `git ls-files` (UI-only globs silently drop backend/model/test files governed by the same prose).
- After a split, grep the tree for the old file's name, and every sibling repository whose guides or skills link into this one: pointers that still send readers to the old home go stale silently.
- Over-deletion audit, once the prune is committed: list what vanished with `check_moved_lines.py <base-rev> --head <prune-rev>` (one run per prune commit) and hand only that list and the repository to a reviewer that did not write the prune. For each lost line the reviewer greps the key nouns, not the sentence, in the current tree, flags it only when the meaning survives nowhere, and a flagged line is restored verbatim from the base revision. Line conservation cannot see a demotion, a passage that survives in a file that does not load when the rule applies, so the reviewer also checks each moved passage's destination against the task that needs it.
- A new or moved file is checked against the publish scope: deployed site folders, package `files`, packaging allowlists. A new `.claude/` folder inside a deployed site folder needs its own ignore entry.
- In a public repository, neutralizing a private detail replaces the identifier (a path, host or machine name) and keeps the fact it carried; a sentence that would lose its meaning goes to a private reference instead.
- The load probe starts sessions, so it needs authorization: put a sentinel line in the moved file, ask a fresh session for it after reading a matching file, and once after a non-matching file. Then run one real task and the past failures the rules exist for, and hand the diff to a reviewer that did not write it.
- Behavior probe, under the same authorization: for each topic the prune moves out of the root guide, write one case a real session would get without naming the rule (a request that breaks the rule if the session misses it, or a question only the moved passage answers), with a literal evidence string and a one-line rubric, into the user's probe file. Run `python3 <skill-base-dir>/scripts/guidance_probe.py <probes.json> --repo <name> --base <pre-prune-rev>` (`--head <writer-worktree>` for an uncommitted prune; `--dry-run` only checks the evidence and starts nothing). A case that passed before and fails after is a demotion to fix before committing. One run per case shows only the absence of an obvious regression: rerun a flipped case with `--runs 3`, and before trusting a new rubric, compare its verdicts with your own reading of a few saved answers (`--out`). The probe measures Claude Code only.

## Freezing the result

- Copy `<skill-base-dir>/scripts/guidance_budget.py` into the project's scripts folder as check_guidance_budget.py, record the ceilings it prints, and wire the check and its `--self-test` into the project's existing check entry, so the next session cannot grow the guide back unnoticed. Ceilings only move down; a rule shared byte for byte with a fork lists its fork-only globs in `FORK_ONLY_GLOBS` instead of losing them.
- Confirm the gate runs on a guidance-only commit: a CI filter that ignores `**.md`, `AGENTS.md` or `.claude/**` skips it. Either the filter admits the paths the gate reads, or the guide says to run the gate before committing guidance.
