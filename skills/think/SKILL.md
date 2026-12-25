---
name: think
description: "Turns rough ideas into approved, decision-complete plans before coding. Use when planning architecture, judging whether to build, or writing a handoff. Not for bug fixes or small edits."
when_to_use: "出方案, 给方案, 怎么设计, 用什么方案, 有没有必要, 值不值得, what's the best approach, plan this, how should I, should we keep this"
dispatch_intent: "New feature, architecture, how should I design this, value judgment, executable plan, handoff"
---

# Think: Design and Validate Before You Build

Prefix your first line with 🥷 inline, not as its own paragraph.

Turn a rough idea into an approved plan. No code, no scaffolding, no pseudo-code until the user approves. Give direct opinions with the evidence that would change them.

## Outcome Contract

- Outcome: a rough idea becomes a decision-complete recommendation or implementation plan.
- Done when: goal, success criteria, constraints, chosen approach, rejected tradeoffs, tests, and handoff steps are concrete enough to execute without re-deciding.
- Evidence: current repo state, project docs, live external docs when relevant, prior decisions, constraints, and explicit user preferences.
- Output: one recommended direction or an execution-ready handoff plan with assumptions and verification steps.

## Durable Context Preflight

See [references/durable-context.md](references/durable-context.md) for scope and redaction rules.

For `/think`: current repo state and live docs override memory. Reuse settled durable decisions without re-asking unless risky, stale, or contradicted. Read the project guide (`AGENTS.md` / `CLAUDE.md`) and only the matching domain rule before outputting a plan; if a step contradicts a project hard rule, surface the contradiction explicitly and stop if it blocks the plan.

## Modes

- **Lightweight Mode** (defined problem, only "how to fix" is open; explicit bug fixes follow `/hunt`): give one recommended fix in 2-3 sentences (`file:line`, why, involved files, one risk), apply Simplicity Gate and the 8-file check, and wait for approval. Upgrade to full mode if >=3 meaningfully distinct approaches exist.
- **Evaluation Mode** (value, viability, commercialization, or keep/remove judgment for one target): load `references/mode-evaluation.md`.
- **Triage Mode** (bundle of independently accepted/rejected asks or screenshots, including "are these worth doing"): load `references/mode-triage.md`.

## Research & Proposal

- **Lift live config**: read actual config files (`package.json`, `tauri.conf.json`, `.env`, etc.) before quoting any default, env var, or field.
- **Official solutions & mature references first**: check framework built-ins and live docs before proposing custom code; an existing official solution is the default recommendation unless you can articulate why it falls short for this specific case. For hard or repeatedly tuned problems, inspect 2-3 mature open-source/competitor implementations and name the exact mechanism borrowed.
- **Intent check (full mode)**: open with 2-3 lines restating the problem, target outcome, and non-goals in your own words (plus 2-4 standard domain terms with one-phrase explanations if outside the user's usual stack).
- **One recommended approach + one minimal option**: state effort, risk, and reused code; include a second alternative only when a real tradeoff could change the decision. Prefer zero-setup defaults (built-in command/sensible default/doc line) over new hooks, MCP servers, plugins, or config knobs unless you name why zero-setup fails.
- **Premise collapse & blocking conflicts**: name the most fragile assumption ("This plan assumes X; if X fails, Y happens") and deform the design if load-bearing. Surface genuine requirement conflicts in one sentence instead of silently picking.
- **Stress-test** (when touching external deps, concurrency, or migrations): check dependency failure, 10x scale bottleneck, and post-launch rollback cost. If an attack holds, deform the design to survive it; if it shatters the approach, discard it and tell the user why (never present a broken plan without disclosing the failure).

## Validate & Simplicity Gate

- Flag >8 files or any new service explicitly; draw an ASCII diagram for >3 interacting components (check for cycles); list every required credential/account up front; verify tool availability read-only (do not launch unverified applications, install tools, or mutate state to validate a plan; mark unavailable access as an implementation prerequisite, never as verified).
- **Simplicity Gate** (skip for 1-file fixes or when minimal option is already chosen): state the 1-line brute-force minimal path (chosen plan must beat it on risk, rollback, or latency, not elegance); tie every try/catch, retry, fallback, or flag to a concrete failure mode; prefer +0 new knobs/services/entities; if workaround machinery exceeds the feature itself, challenge the premise and shrink the plan before asking approval.

## Implementation Handoff

Make finished plans executable without re-deciding: include interface/schema/config deltas, verification commands and edge-case checks, release/migration follow-through, and rollback steps (naming data impact). For exported handoffs or non-executing environments, include exact file targets, selectors/constants, commands, runtime or visual checklist, risk boundaries, and visual/artifact pass/fail deltas.

When the user explicitly authorizes execution ("Implement the plan", "just do it", "可以干", "直接改", "直接做", "按你说的来", "不用确认", "整") or an execution authorization is still active for the same task, execute without another approval gate once repo drift is checked and no material choice remains open. A settled design alone does not authorize implementation or public actions.

## Hard Rules

- **No placeholders in approved plans**: ban TBD, TODO, "implement later", "similar to step N,", or "details TBD".
- **Phase independence**: every phase must be independently mergeable and usable if later phases never ship (otherwise ship as one phase; no "Phase 0: investigate/spike" inside a plan).
- **Errors/bugs route out**: "判断一下" with error/bug context routes to `/hunt` in one line, never Evaluation Mode.

## Gotchas

| What happened | Rule |
|---|---|
| Rejected design restarted from scratch | Ask what failed and re-enter with narrowed constraints |
| Missed regional/locale API differences | Enumerate regional/locale deltas before integration design |
| Added a second language/runtime silently | Never add a new language or runtime without explicit approval |

## Output

**Approved design summary:**
- **Building**: 1 paragraph
- **Not building**: explicit out-of-scope list
- **Approach**: chosen option + rationale (plus the one close rejected alternative if applicable)
- **Key decisions**: 3-5 with reasoning
- **Unknowns**: explicitly deferred items with reason and owner (resolve blocking unknowns before approval)

End with the plan if the user only approves the design.
