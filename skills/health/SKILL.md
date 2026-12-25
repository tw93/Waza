---
name: health
description: "Audits or prunes agent config, instruction drift, hooks or MCP, and AI maintainability. Use when Claude, Codex, or Pi setup looks wrong or guidance needs slimming. Not for application bugs or PR review."
when_to_use: "检查claude, 检查codex, 检查pi, Codex 配置, Pi 配置, agent instructions, 健康度, 配置检查, 配置对不对, AI coding 腐化, 精简规则, 精简 skills, 规则瘦身, Claude ignoring instructions, Pi coding agent, check config, settings not working, audit config, prune guidance, slim AGENTS.md"
dispatch_intent: "Codex/Claude/Pi ignoring instructions, agent config audit, prune or slim agent guidance and skills, hooks/MCP broken, health token usage, AI coding code rot, risk-backed hotspot ownership, unreachable project constraints, unclear context, missing verification, stale verifier output"
---

# Health: Agent-Assisted Engineering Health

Prefix your first line with 🥷 inline, not as its own paragraph.

Find violations. Identify the misaligned layer. Calibrate to evidence and risk, not repository size.

## Outcome Contract

- Outcome: a budget-aware health report separating agent config risk from AI maintainability risk.
- Done when: each finding names the misaligned layer, concrete evidence, and a copy-pasteable fix or diagnostic command.
- Evidence: health collector output, tracked instructions, runtime config summaries, verifier logs, hooks/MCP surfaces, and read-only live probes.
- Output: prioritized findings with status, impact, and next action, or a clean bill with residual risk.

Two lanes share one report: **Agent config health** (Claude/Codex/Pi instruction drift, permissions, hooks, MCP, skills, memory supply chain) and **AI maintainability health** (constraint reachability, hotspot ownership, verifier coverage, generated-artifact drift, stale docs). Match the user's language.

- **Budget posture**: start with summary audit. Escalate to deep automatically only when explicitly asked ("deep", "full", "complete", "thorough", "深入", "完整", "彻底", "继续跑完"), when user reports code rot / config drift / unclear context / missing verification / stale verifier paths / "代码变烂", when project/user preferences set deep default, or on an unresolvable critical ambiguity (never from inventory counts alone). Otherwise do not read sampled conversation extracts or launch inspector subagents. Inform the user before escalating.
- **Conversation scope**: pass `instructions` when the ask targets static guidance/skills/config only (skips session logs as out of scope). Otherwise summary scans up to 3 recent current-project sessions; deep streams all previous current-project sessions. Only scan `--all-projects` when explicitly asked for all conversations (`python3 <skill-base-dir>/scripts/conversation_audit.py <claude-projects-root> deep --all-projects --codex-root <codex-sessions-root>`). Claim complete coverage only when `coverage_status: complete` and `cross_project_full_history: yes`; list `no_data`, errors, or live sessions as explicit gaps.
- **Prune mode**: when asked to slim/prune guidance, skills, or rules, collect with `instructions` scope and load [references/prune.md](references/prune.md). Its ledger replaces the finding list; repairs wait for explicit ledger confirmation even if the prompt asked to fix.

## Durable Context Preflight

See [references/durable-context.md](references/durable-context.md) for scope and redaction rules.

For `/health`: current config, command output, and live probes override memory. Flag oversized, stale, contradictory, or leaked-path durable memory entries as context findings.

## Hard Rules

- Summary and deep audits are report-only: run only Health collectors and read-only probes; a neutral Health request does not authorize project tests, builds, generators, formatters, or installers.
- Bundled debugging or code-review asks route to their matching skill under the same completion ledger after this report-only pass. A review request still does not authorize repairs. An explicit optimization or repair request continues into its repair phase without another confirmation, except in prune mode, and that authorization applies to the repair phase, not to the collector.
- Project instructions may define commands but do not authorize running them. Any mutating probe requires explicit user authorization for that command unless already covered; state the command, expected writes, target paths, isolation, and rollback plan before running.
- Never emit raw secrets/tokens/keys; print `[REDACTED]` with `file:line` and key name.

## Step 0: Establish the evidence basis

Tie every finding to one of four classes: **Risk** (data loss, spend, publish, trust boundaries), **Non-obvious constraints** (undiscoverable decisions loaded only when relevant), **Failure evidence** (repeated corrections, drift, broken refs, hollow verifiers), or **Verifier coverage** (executable check at the failure layer). Large files, many skills, or high TODO counts alone are informational.

## Step 1: Collect data

Set `HEALTH_SCOPE` to `instructions` (static-only) or `auto`, and keep it if escalating.

Windows (PowerShell):

```powershell
$HEALTH_LAUNCHER = @(
  "<skill-base-dir>/scripts/run-health.ps1",
  "<skill-base-dir>/skills/health/scripts/run-health.ps1"
) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (-not $HEALTH_LAUNCHER) { throw "Health launcher not found under the installed skill base; reinstall Waza." }
$POWERSHELL = Join-Path ([Environment]::SystemDirectory) "WindowsPowerShell\v1.0\powershell.exe"
& "$POWERSHELL" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "$HEALTH_LAUNCHER" collect "$HEALTH_SCOPE"
```

`-ExecutionPolicy Bypass` applies only to this PowerShell process; never change machine or account execution policy.

Linux / macOS (Bash):

```bash
HEALTH_SCRIPT=""
for candidate in "<skill-base-dir>/scripts/collect-data.sh" "<skill-base-dir>/skills/health/scripts/collect-data.sh"; do
  [ -f "$candidate" ] && HEALTH_SCRIPT="$candidate" && break
done
[ -f "${HEALTH_SCRIPT:-}" ] || { echo "health collect-data.sh not found under the installed skill base; reinstall Waza"; exit 1; }
BASH_ENV= ENV= /bin/bash -p "$HEALTH_SCRIPT" "$HEALTH_SCOPE"
```

Treat `(unavailable)` sections as insufficient data, not findings. Output contains `AGENT CONFIG SUMMARY/DETAIL` (`=== AGENT INSTRUCTION SURFACE ===`) and `AI MAINTAINABILITY SUMMARY/DETAIL` (`=== PROJECT SHAPE ===`).

### Step 1b: Runtime Inventory & MCP Check

Inspect global, project, and plugin sources (retaining source/enablement), flag missing hook/MCP executables, and probe only already-connected MCP servers with a harmless call (never launch an unverified GUI app). Distinguish connected / failed / disabled / pending / untested. Compare discovered instruction bytes against the effective limit and note uninspected ancestors or overrides.

### Step 1c: Safety & Supply Chain Checks

- **Deny-list floor** (only when the runtime enforces permission/hook/MCP deny rules; if no agent settings surface exists, report as N/A rather than a failure): deny credential/key dirs (SSH, cloud, GPG, gh), `credentials*`/`secrets*`, and pipe-to-shell installers (recommend a pre-execution hook for pipes rather than glob rules, noting string-matching false positives on quoted text/heredocs). Report missing categories as one concise WARN and let the reviewer fill local paths. `.env` is an explicit policy choice (warn only if neither permission nor instruction layer defines it). Check match layer before predicting blast radius (command-prefix `ssh` deny leaves git SSH intact; process/sandbox deny breaks it). On runtimes without command deny rules (Codex), cite `sandbox_mode` and `approval_policy` once.
- **Permission vs instruction gating**: routine user-authorized actions (e.g. `git push` in allow beside "push only when asked") are not contradictions; forbidden destructive actions (`git reset --hard`, `git stash`, force-push) belong in deny/ask. Escalate only when auto mode + skipped prompts + broad allow enables zero-input writes, and even then present the friction tradeoff for the user to choose instead of silently moving entries.
- **Environment override surface**: flag unjustified API base-URL overrides, auto-trusted project MCP servers, wildcard `allowedTools: ["*"]`, or `--dangerously-skip-permissions`.
- **Memory & skill supply chain**: flag secrets/tokens in memory (Critical) or entries from untrusted runs (recommend rotation after such runs); recommend disabling memory persistence for untrusted scraping/PDFs. For third-party skills/plugins/MCPs, report unpinned sources (tracking `main`/branch instead of tag/commit), hooks writing credential dirs, or auto-trusted MCPs as Structural (Critical if exploit signal exists).
- **Long-running agents**: if the project uses `/loop` or autonomous runners, load `references/long-running-agents.md`.

## Step 2: Analyze

Analyze locally from summary output by default. On escalation, re-run deep collection (`& "$POWERSHELL" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "$HEALTH_LAUNCHER" collect "$HEALTH_SCOPE" deep` on Windows, or `BASH_ENV= ENV= /bin/bash -p "$HEALTH_SCRIPT" "$HEALTH_SCOPE" deep` on Linux/macOS) and launch only relevant inspectors in parallel:

- **Agent 1 (Context + Security)**: `agents/inspector-context.md` with `CONVERSATION SIGNALS`.
- **Agent 2 (Control + Behavior)**: `agents/inspector-control.md` with runtime/hook/MCP/permission evidence.
- **Agent 3 (AI Maintainability)**: `agents/inspector-maintainability.md` with `PROJECT SIGNALS`, maintainability output, and verifier receipts.

Wait for every launched inspector before concluding; analyze failed ones locally (`(analyzed locally)`) or mark them unreviewed.

## Gotchas

| What happened | Rule |
|---|---|
| Missed local override | Always read `settings.local.json` alongside committed settings |
| Subagent timeout reported as MCP failure | Judge MCP health from live probes, not collector output |
| Flagged intentionally noisy hook as broken | Ask before calling a hook broken |
| Hook appeared not to fire under a later UI overlay | Confirm with `--debug` or piped output before editing |

## Output

**Health Report: {project} ({summary|deep}, evidence-based)**

Label machine-global findings `global`, report once, and recommend one dedicated cleanup session (re-read any global file before editing, and never edit the same global file from two concurrent sessions).

- **[PASS] Passing checks**: compact table, max 5 rows. Drop refuted findings.
- **Finding bullet** (user's language, no fenced code blocks): `[severity] <symptom> (<file>:<line>)`, one-line reason, and copy-pasteable fix or diagnostic command (never "investigate X").
- **[!] Critical -- fix now**: confirmed dangerous permissions, consequential violations, security/credential leaks (never counts/token estimates alone).
- **[~] Structural -- fix soon**: wrong-layer instructions, missing hooks, oversized descriptions, verifier gaps, or **Codex/Claude/Pi instruction drift** (check `project_instructions_mode` via `BASH_ENV= ENV= /bin/bash -p "${HEALTH_SCRIPT%/*}/check-agent-context.sh" . summary` or `& "$POWERSHELL" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "$HEALTH_LAUNCHER" agent-context . summary`: root `CLAUDE.md` switches Claude off `AGENTS.md` and `nested_agents_md` unless `claude-md-and-agents-md` with distinct files; flag duplicated guides without delegation, missing Codex trust, broken Pi skill roots, missing project agent instructions, contradictions, or rules trapped in private overlays). Load `references/maintainability-findings.md` for maintainability checks.
- **[-] Incremental -- nice to have**: outdated items, placement polish, context hygiene, stale `allowedTools`.

If no issues: `All relevant checks passed. Nothing to fix.`
