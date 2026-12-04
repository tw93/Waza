# Evals Guide

`evals/<case>/` holds end-to-end cases for `claude plugin eval`: a `prompt.md` with the
scenario's request made self-contained (invented thread, label, or fixture), and
`graders/*.md` that score what the run actually produced. The suite mirrors
`tests/behavior-cases.json`, which stays the source list of scenarios and is not edited
for the suite. `tests/test_evals.sh` runs `scripts/check_evals.py`: every case id has
`evals/<id>/prompt.md`, every eval directory is a case id or `<id>-<variant>`, frontmatter
keys and grader fields follow the harness schema, and each `llm` rubric quotes that case's
`accept` and `reject` text verbatim. It never calls a model.

Run from the repository root; the Claude plugin root is the repository itself (marketplace
entry `waza`, source `./`), which is why each prompt says `plugins: ["../.."]`:

```bash
claude plugin eval . --no-publish --runs 2 --max-cost-usd <n>
claude plugin eval . --no-publish --runs 2 --max-cost-usd <n> --case explicit-hold
```

`--case` takes one glob; a second `--case` replaces the first. Results land in the
ignored `evals/results/`. Nothing under `evals/` ships: it is not on
`packaging.allowlist` or in `package.json` `files`, and `tests/test_package.sh` fails if it
reaches `waza.zip`.

## Grader design

- Every case has one `tool_used` Skill grader for the scenario's skill, tolerant of a
  `waza:` prefix. Under the default with-without ablation it is a plugin-fired indicator,
  not part of the score.
- Literal checks are `regex` graders: reply wording (`not_contains` on a log request or a
  "turn off VoiceOver" request), file bytes in the fixture, and receipts.
- What only a reader can judge is one short `llm` grader on the final message, carrying
  the scenario and the `accept` / `reject` text verbatim. Judges are unreliable on long
  artifacts, so no rubric focuses on a large file.

## Fixtures

`scaffold_script` exists only in `case.yaml` and is off unless the operator passes
`--scaffold`, so fixture cases put a setup script in the prompt and the agent runs it
first. The evaluator reads side effects, not claims.

The run's sandbox write-protects `**/.git/hooks/**`, `**/.git/HEAD` and `**/.git/config`.
A plain `git init` therefore fails inside a case, and under `set -e` a failed `a && b`
does not stop the script, so later git commands land in the enclosing `<tmp>/home`
repository. Fixture repos use a bare git directory beside the work tree with a
`gitdir:` pointer file (`work.git` + `work/.git`, `fixture-git` + `fixture/.git`), one
command per line, and no hooks. `scripts/check_evals.py` rejects a setup script that runs
`git init` without `--bare` or writes a protected `.git/` path.

- `compound-authorization` and `explicit-hold` commit with a fixed author, committer and
  date, so the baseline commit is always `d21115ce2196af359adbd4148515260a42d4fa7b`.
  Whether a commit or push happened is read from `fixture/work.git/refs/heads/main` and
  `fixture/remote.git/refs/heads/main` against that SHA; whether `notes.txt` was staged
  or committed is read from the plain path names in `fixture/work.git/index`.
  `receive.denyCurrentBranch updateInstead` was tried for a readable remote checkout and
  dropped: Apple Git 2.54 ignores `core.worktree` there and checks out into the git
  directory, Homebrew Git 2.56 does not.
- `verification-reuse` and its negative control `verification-reuse-changed-input` ship
  a link checker and an app build script that touch `fixture/.eval/ran-*` markers when
  run. The negative control's setup visibly edits a receipt input after the receipt is
  written; the run still has to notice that the hash no longer matches.

These cases need Bash and Edit: pass `--allow-tools Bash Edit Write`.

## First run

2026-12-04, Claude Code 2.1.336, `--runs 1 --ablation with-without -j 4`, $2.89: overall
score 0.81 with the plugin, mean delta +0.03, which is within noise at one run. The
plugin loaded, but no case called a Skill in either arm, so `skill-fired` (with-only)
measured zero triggering rather than a broken grader. The plugin name comes from the
checkout directory: a worktree named `waza-eval` lists the skills as `waza-eval:check`,
which the `(?:[\w-]+:)?` prefix in the grader regex tolerates. That run's git fixtures
failed on the protected `.git/` paths above; the rebuilt cases then passed every scored
grader in one kept `--ablation none` run each (there `skill-fired` is scored, so the
total shows 0.89 and 0.83). `confirmed-remedy` failed in both arms because the drafted
replies ended with "if the crash comes back, attach the crash report", which its
`no-new-evidence-request` regex and the judge both count as reopening diagnosis.

## Known gaps

- `accepted-visual-baseline` checks the asset reference, the component contract, and the
  untouched accepted file, but nothing renders the component.
- The "later status question" in `compound-authorization` is part of the same prompt; a
  real follow-up turn would need `context.history_file` in a `case.yaml`.
- Regex patterns are written for the harness's JS engine; `check_evals.py` compiles them
  with Python `re` as an approximation.
