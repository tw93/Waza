# Waza Skill Design Rules

Moved verbatim from `AGENTS.md` so non-authoring turns (scripts, packaging, CI, tests) do not pay the startup context tax. Read before adding or rewriting a skill, rule, or reference.

## Skill Design Rules

The doctrine behind every rule below: give the model the target, not the path. A skill that spells out the route buys compliance and loses the judgment that makes the model worth calling; state what "done" looks like and let it route. A step is route when removing it lets the model reach the same result another way; it stays only when the order is the constraint (verify before publish, confirm before delete). Health's prune mode (`skills/health/references/prune.md`) applies these rules to a user's own guidance.

Before adding a capability, decide the layer deliberately:

| Question | Yes | No |
|---|---|---|
| Does the user need judgment, adaptation, or follow-up questions? | Skill | Script or rule |
| Does the same input always produce the same output? | Script or rule | Skill |
| Is it a lookup, list, status check, or invariant check? | Script or rule | Skill |
| Does behavior shift with conversation context? | Skill | Script or rule |

Examples: `verify_skills.py` is a script; `rules/english.md` and `rules/chinese.md` are rules; `/think`, `/hunt`, `/check`, and `/health` are skills.

- Put adaptive, judgment-heavy workflows in skills.
- Put deterministic checks, lookups, and table-driven validation in scripts.
- `rules/anti-patterns.md` owns cross-skill behavioral guardrails (AI failure modes that apply regardless of active skill). It ships on disk in the full plugin, the Codex plugin and the Desktop ZIP but loads only after `setup-rule.sh`, and `npx skills add` and the per-skill plugin entries install the skill directory alone, so a guardrail that must hold for every install needs its operative sentence in the skill body; the table is the canonical statement, not the delivery. Per-skill gotchas stay in each `skills/*/SKILL.md` Gotchas table; a gotcha belongs in `rules/anti-patterns.md` only when it applies identically across all eight skills.
- Catalogs consolidate, they do not accumulate. This covers `rules/anti-patterns.md` rows and every reference example list, banned-phrase list, and replacement table (`skills/write/references/*`, `skills/ui/references/*`, and the like). Before adding a row, pattern, banned phrase, or example, find the existing row or principle it instantiates and fold it in; never append a near-synonym or a third encoding of a rule already stated above. Keep wording generic enough to ship outside this repo. A reference file that re-lists items it already covers under a numbered pattern is drift, not coverage.
- The no-op test prunes skill prose sentence by sentence: a line earns its place only if it changes behavior versus the model's default. Remove proven no-ops such as generic exhortations, and merge repeated constraints without losing their triggers, exceptions, or scope. When unsure whether a line changes behavior, preserve it until a concrete comparison resolves the uncertainty.
- Rule and reference prose names the smell, it does not preach the virtue. This covers `rules/*.md` and `skills/*/references/*` alike: name the failure as a noun in the convention the file already uses (`报告腔`, `讲解腔`, `专家腔`) and let the NO/OK examples do the correcting. Never state a `be X` goal, and never open an anti-preaching rule with a preachy intro; an imperative heading becomes a noun smell-name.
- Leading words collapse a restated quality into one pretrained token the model already thinks with: `fast, deterministic, low-overhead` becomes a `tight` loop; `a repro you trust` becomes the loop that goes `red` on the bug. One token anchors a whole region of behavior and gives a sharper hook than the spelled-out triad, at fewer tokens. When a skill states the same quality three times, that is the passage to collapse into a leading word.
- Keep `skills/RESOLVER.md` in sync when a skill description, trigger, or scope changes.
- Keep each `description` short and precise (<=250 chars): what it does, when to use it, and a `Not for` exclusion. Do not pad with synonym lists or "in any language" coverage; multilingual aliases belong in `when_to_use`.
- Write skill entrypoints outcome-first: name the target result, what counts as done, which constraints and evidence matter, and what the final answer or artifact should look like. Keep detailed process in references.
- `SKILL.md` carries what every run of that skill needs; a body only some runs need belongs in `references/`, reached from a picker row or a conditional line that names the trigger. Mutually exclusive modes are the clearest case: a diff review should not pay for the release, triage, and audit playbooks. Deterministic checks keep going to `scripts/`; this rule is about where the judgment prose loads, not about splitting a skill.
- Keep all eight `SKILL.md` on one skeleton so they read as a set: a `🥷` first line and one-line tagline, then Outcome Contract, then Durable Context Preflight (right after it, for skills that read memory), then modes, the must-obey list, Gotchas, and Output. Use one name per concept across skills (`Hard Rules` for a skill's must-obey constraints; `Hard Stops` is check's separate merge-blocker list). Tables are compact `| a | b |` with no hand-aligned spacing; a numbered step sequence stays contiguous, with side-checks grouped under a step rather than wedged between two.
- Describe chat output fields as plain Markdown prose or short bullets in the user's language, never inside an untagged fenced code block: models copy a fenced template literally and emit a raw English monospace receipt into non-English chats. Executable snippets keep their language tag (`bash`, `powershell`); `verify_skills.py` rejects untagged or plain-text fences in `SKILL.md` and `mode-*.md`.
- Eight skills is the hard cap. Do not propose a 9th skill or split an existing one. Behavior additions land in `references/`, `rules/`, `scripts/`, or `rules/anti-patterns.md`, not as a new skill.
- Keep generic programmer capabilities in Waza. Project-specific constraints should be extracted from public repository context or user-provided task context.
- On runtimes without a built-in reviewer, `code-review` is an invocation alias for Waza `check`, not a separate generic skill. Claude Code has its own `/code-review`.
- Skill names stay short verbs (`check`, `think`). Decline requests to rename them or to prefix the skill names with `waza-`; a collision with another installed skill is solved by trimming the user's installed skills, not by renaming Waza's. The `waza-<name>` per-skill plugin ids in `.claude-plugin/marketplace.json` are the host's install namespace, not skill names, and are unaffected; invocation already namespaces as `/waza:check`.
- Waza `check` must remain project-aware without depending on unpublished local files. It extracts commands, generated artifacts, risk areas, and release rules from the target diff, public docs, manifests, CI config, and user-provided context.
- Keep distribution files self-contained for Claude Desktop and plugin installs. The release ZIP may inline sub-skill bodies into a generated root `SKILL.md`; source-of-truth skill content remains under `skills/*/SKILL.md`.
- Keep the README easy to enter: a new reader should understand Waza in 30 seconds. Preserve the author's voice, accepted structure, and useful examples; remove repetition without imposing a shorter overall length. Detailed workflow rules belong in `skills/<name>/SKILL.md`, `rules/*.md`, or this file. Do not stack promotional sections at the top, and close promotional or provider-advertising PRs (banners, model lists, UTM links) in one sentence instead of merging; the README stays short and provider-neutral.

## Adding Or Changing A Skill

Use this path for any new skill or meaningful behavior change:

1. Create or update `skills/<name>/SKILL.md`; keep the description short, precise, and triggerable, and include a `Not for ...` exclusion. Do not add a version field to frontmatter; `VERSION` is the single source of truth and the verifier rejects `metadata.version`.
2. Update `skills/RESOLVER.md` routing rows so the new skill or changed scope is reachable; never hand-edit `.claude-plugin/marketplace.json` (run `make regenerate` instead).
3. Keep Waza public: extract project-specific details from public repo context at runtime instead of hardcoding private paths, credentials, or one-machine workflow.
4. Put deterministic enforcement in `scripts/` or `rules/`; keep only adaptive judgment in the skill body.
5. If the new skill ships a new top-level asset (new dir under root, new helper script the user needs), add the path to `packaging.allowlist`. Default behavior is exclusion.
6. Run `make regenerate` after frontmatter / VERSION edits, then `make test` and `make package` before release handoff.
