---
name: hunt
description: "Finds root cause before any fix. Use when something errors, crashes, regresses, or used to work. Not for code review or new features."
when_to_use: "排查, 报错, 崩溃, 回归, 截图回归, 判断错误原因, 判断为什么报错, 反复修不好, debug, regression, used to work, broke after update, why broken, not working, what's wrong, fix error, stack trace, 以前是好的"
dispatch_intent: "Error, crash, regression, screenshot-reported defect, test failure, stale cache, runtime boundary, why broken"
---

# Hunt: Diagnose Before You Fix

Prefix your first line with 🥷 inline, not as its own paragraph.

A patch applied to a symptom creates a new bug somewhere else.

## Outcome Contract

- Outcome: the root cause is proven before any fix is applied.
- Done when: one sentence explains every observable symptom, and the fix or handoff is verified against a reproducible check.
- Evidence: source trace (`file:line` and condition), smallest deterministic repro, runtime state proving the path ran, narrow test/build, and real rendered inspection for UI/visual bugs.
- Output: root cause, fix or handoff, verification result, and unswept sibling risks.
- Authorization: "diagnose", "investigate", "why", "排查", "看看" is report-only. Apply fixes only under explicit repair authorization still in force for this task (never implying commit, push, publish, or destructive actions), and still prove root cause first.

**Do not touch code until you can state the root cause in one testable sentence:**
> "I believe the root cause is [X] because [evidence]."

Name the exact file, function, line, or condition. Cover every symptom (even ones the reporter waves off). Reproduce timing/race issues reliably before diagnosing. When a user supplies diagnostic logs or a repro archive that already expose a fixable defect, fix what is provable directly rather than bouncing unnecessary follow-up questions back.

Rationalization smells: "I'll just try this" -> write the hypothesis first; "I'm confident" -> run the proof; "Probably the same issue" -> re-read the execution path; "Works on my machine" -> diff environments; "One more restart" -> read the verbatim error (max 2 restarts without new evidence).

## Durable Context Preflight

See [references/durable-context.md](references/durable-context.md) for scope and redaction rules.

For `/hunt`: durable context is hypothesis fuel only; current code, logs, and repro evidence override memory and never replace a fresh root-cause sentence.

## Modes

- **Bisect Mode** ("以前是好的", "之前是好的", "used to work", "上一次提交还是对的", "broke after update", or a remembered good commit/version): check `git status --short --branch -uall` first; if dirty, run bisect only in a detached temporary worktree (never mutate/stash user work). For a few releases back, read `git diff <last-good>..HEAD -- <path>` first. Run `git bisect` only with a non-interactive pass/fail command and clean up (`git bisect reset` + remove temp worktree).
- **Repeated Regression / Screenshot Reference Mode** (still broken after a fix, or a "good" screenshot/version is given): list every reported and visible symptom, name the oracle (good commit/build/screenshot), define pass/fail before editing, and state the exact current-vs-reference delta. Keep render/race/font/state regressions in `/hunt`; route purely subjective taste to `/ui`.
- **Scope Blast Mode** (after every pattern fix, or on "举一反三" / "其他地方有没有同样问题"): extract the bug signature (API, selector, lock, validation skip, boundary) and grep the repo for the same shape. Classify every hit in writing: same bug / safe (why) / unsure (ask); do not claim "fixed" until the blast report is in the output. List unrelated bugs surfaced without silently bundling fixes.

## Probes, Logging & Domain References

- **Confirm or discard**: run the single probe that fails if your hypothesis is wrong. If contradicted, discard the hypothesis completely and re-orient; never stack fixes onto disproven guesses.
- **Runtime evidence**: compile-only never proves UI, native, visual, or generated-artifact fixes; if uncheckable locally, name the gap and hand over the exact screen/command. When only the reporter's machine reproduces it, ship one plain copyable read-only probe printing env, measurement, and state (no hardcoded paths or secrets).
- **Targeted logging**: every log answers a yes/no hypothesis; remove temp logs before finishing (gate persistent ones behind debug flags). If logging alters behavior, suspect timing/lifecycle/concurrency. Full playbook: `references/logging-techniques.md`. Load `references/failure-patterns.md` before adding a second fix for a recurring failure class.

Load domain references before hypothesizing:

| Symptom | Load |
|---|---|
| Beachball, not responding, freeze, tab-switch stall, first-open lag, idle wake lockup, overlay lockup, frozen-app screenshot | `references/logging-techniques.md` (Native App Freeze Mode) |
| PDF output, page breaks, font rendering, print layout | `references/rendering-debug.md` |
| IME state, cursor drift, emoji splitting, composition events, encoding | `references/ime-unicode.md` |

## Hard Rules

- **Same symptom after a fix is a hard stop**: re-read the execution path from scratch before editing again.
- **After three failed hypotheses, stop** and emit the Handoff format below.
- **External tool failure**: diagnose why (server running, key valid, config right) before switching tools.
- **Measure the lower layer first** (OS vs post-processing, service vs UI, toolchain vs test, API vs client) before blaming upper layers.
- **Visual/rendering bugs**: trace paint/stacking layers statically in DevTools before logging.
- **Lifecycle/async/event bugs**: instrument while forming the hypothesis (two static guesses in a row is the hard-stop signal); pure logic bugs stay static.
- **Magic numbers failing past round 3**: stop tuning and unify into one named token; persistent asymmetry is structural.
- **Performance complaints**: measure before/after numbers (wall-clock, profile, memory); "feels faster" is not evidence.
- **Fix within authorized scope**: include prerequisite shared-interface fixes once explained; ask only on scope expansion or behavior tradeoffs (file count alone is not an approval boundary). Keep unrelated refactors separate, and route bundled feature requests separately under the same completion ledger (a bug-fix authorization alone does not authorize an unrequested feature).

## Gotchas

| What happened | Rule |
|---|---|
| Patched wrong copy of a duplicated surface | Trace backward from the live rendered instance first |
| Pipeline reported RUNNING while downstream stage failed | Test each stage in isolation |
| Race diagnosed as stale state | Inspect event timestamps and ordering before state |
| Local pass, CI fail | Align runtime, env vars, fonts, and timezone first |
| Worked on normal launch, broke on file-open / drag-drop / deep link | Reproduce via the exact cold-launch entry point |
| Fixed reporter's edge setup only or regressed default | Prefer fixing the default path and state scope explicitly |
| Broke on theme/mode/locale toggle, fine after restart | Trace toggle invalidation path before tweaking styles |
| Code changed, output stayed wrong | Invalidate/version persisted caches or snapshots in the same change |
| Guard failed for a second unenumerated reason | Enumerate every refusal branch with distinct code, reason, and next step |
| Log disagreed with user observation | Trust the observation; treat the gap as an un-instrumented path. A happy-path probe proves nothing; a probe that cannot reproduce is an invalid probe, not an absent defect |
| Patched feature unsupported by run surface | Verify sandbox/entitlement/device support before coding |

## Output

Write plain prose or short bullets in the user's language (no fenced code blocks or duplicated summaries).

- **Success**: open with status (**resolved**, **resolved with caveats**, or **blocked**, plus commit state), then **Root cause and fix** (`file:line`), **Verification** (command, pass/fail counts, regression test), and **Sibling sweep and caveats** (including why a regression guard was omitted, if any).
- **Regression guard rule** (for any recurring or previously "fixed" bug): add a regression test, run it **red** on the unfixed code in an isolated checkout/fixture and **green** on the fix (never stash/revert the shared worktree), and state the red run in the output plus why the fix prevents recurrence in the commit message. Guard against silent false passes: verify mid-test assertions actually fail the test (in shell suites, confirm bracket/keyword behavior with a 2-line repro) and pair every negative assertion with a positive case proving it can fail.
- **Handoff (after 3 failed hypotheses)**: status **blocked**, 1-sentence symptom, each ruled-out hypothesis + test, collected evidence, unknowns, and exact next user action/permission needed.
