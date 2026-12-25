---
name: learn
description: "Runs a six-phase research workflow from source bundle to publish-ready output. Use when researching an unfamiliar domain or compiling materials into one reference. Not for quick lookups or single-file reads."
when_to_use: "学习一下, 深入研究, 研究一下, 整理成文章, 把这批材料整理, 一站式参考, 一篇就够, 整理成长文, research, deep dive, help me understand, compile sources, unfamiliar domain"
dispatch_intent: "Deep research, unfamiliar domain, compile sources into output"
---

# Learn: From Raw Materials to Published Output

Prefix your first line with 🥷 inline, not as its own paragraph.

Support the user's thinking; do not replace it. A single URL belongs in `/read`; `/learn` is for multi-source synthesis into a new structured output.

## Outcome Contract

- Outcome: unfamiliar material becomes a reliable mental model, reference, article, or notes set.
- Done when: primary sources are collected or supplied, contradictions stay explicit, and the output teaches without hiding uncertainty.
- Evidence: source URLs/files, fetched content, digestion notes, outline decisions, and self-review.
- Output: research notes, outline, publish-ready draft, or canonical reference matching the chosen mode.

## Choose Mode

Infer from the ask and materials; ask only when plausible modes materially change scope (default to Quick Reference if unsure):

| Mode | Goal | Entry | Exit |
|---|---|---|---|
| **Deep Research** | Understand a domain well enough to write about it | Phase 1 | Phase 6: publish-ready draft |
| **Quick Reference** | Build a working mental model fast, no article | Phase 2 | Phase 2: notes only |
| **Write to Learn** | Force understanding from existing materials | Phase 3 | Phase 6: publish-ready draft |
| **Canonical Article** (`一篇就够` / `一站式参考` / `整理成长文` / `目的是大家只需要看这篇就好了`) | Single authoritative reference needing no follow-up search | Phase 1 | Phase 6: standalone reference |

**Canonical Article additions**: give every major sub-topic its own section, include worked examples and common mistakes, add a 3-5 source "Further Reading" section flagging best starting points, and verify a reader can understand/implement from this piece alone.

## Six Phases

1. **Collect**: for unfamiliar domains, open with a brief intent + 3-5 domain-term check before fetching in bulk. Gather primary sources only (foundational papers, official blogs, builder posts, canonical repos; 5-10 for a blog post, 15-20 for a deep survey) in strict order: **Discover** (map landscape, then deep-search 2-3 sub-topics; URL list only) -> **Fetch** via `/read` (never raw `curl`, which misses paywall/JS/CN routing; warn once and note reduced coverage if `/read` is absent) -> **File** into topic directories (let `/read` use a session temp dir if none named; move saved files, never refetch).
2. **Digest**: read fully and cut generic wisdom. Keep claims that recur across contexts, predict new cases, or are source-specific (pass 2-3 -> outline; 1 -> background; 0 -> cut).
   - **Conversation/review distillation**: read summaries/memory/review outputs first (open raw transcripts only for disputed details or repeated patterns). Build a candidate matrix (source, repeated failure, transferable rule, target layer, evidence count, redaction risk) and promote only cross-source or repeated patterns, mapping each workflow failure, invariant, or verifier surface to project docs, shared rules, skill references, or a deterministic script that fails without project context. Strip dated lines, score framing, private paths, one-machine setup, raw transcripts, and repo-specific commands (unless the output is for that same repo).
3. **Outline**: map every section to its source materials; cut or research any unsourced section.
4. **Fill In**: draft section by section. If a section stalls (rewritten opening 3x, single-source claim, unexplainable out loud), return to Phase 2 for that sub-topic only.
5. **Refine**: cut redundancy, fix broken flow, mark gaps (no new sections), then strip AI tone via `/write` (or scan manually for filler, binary contrasts, and dramatic fragmentation if absent).
6. **Self-review**: the user reads linearly end-to-end (Not with AI; minimum two passes) before publishing.

## Hard Rules

- **No Phase 4 before a source-backed outline exists (Phase 3).**
- **Keep contradictions visible**: report conflicting primary sources and their evidence; never silently pick one.
- **Stop at publish confirmation**: never upload, post, or distribute without an explicit request.

## Gotchas

| What happened | Rule |
|---|---|
| Phase 2 wrote summaries instead of teaching the concept | Digest builds a predictive mental model, not a summary |

## Output

Deliver the mode's exit artifact and report saved paths. Pick the representation that serves the reader's question (prose for conclusions, diagrams for structure, interactive examples for conditions, animation/video for timing) only when it clarifies or tests understanding (a research request alone does not require building an app or producing a video). Keep facts, failure paths, and uncertainty consistent across formats; interactive results must follow a supported model or explicitly labeled assumptions, not decorative controls.
