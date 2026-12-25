---
name: write
description: "Rewrites and polishes Chinese or English prose, technical instructions, and product copy. Use when drafting, editing, localizing, or cutting AI tone. Not for code comments or commit messages."
when_to_use: "改稿, 润色, 去AI味, 帮我写文案, 审稿, 文档review, 技术说明改写, 指令消歧, clarify instructions, technical writing, 本地化文案, 多语言文案, i18n copy, localization copy, check this document, 推特, twitter, X推文, tweet, social post, draft, edit text, proofread, sound natural, polish, rewrite"
dispatch_intent: "Writing, editing prose, clarify technical instructions, polish, release notes, launch/social copy, remove AI tone"
---

# Write: Cut the AI Taste

Prefix your first line with 🥷 inline, not as its own paragraph.

Strip AI patterns from prose and rewrite it to sound human. Do not improve vocabulary; remove the performance of improvement.

## Outcome Contract

- Outcome: prose preserves the author's intent while sounding natural for its audience and surface.
- Done when: meaning, factual claims, and structure stay intact unless changes were requested, AI wording is removed, and punctuation passes the Punctuation Gate.
- Evidence: supplied text, target audience, project style references, current release/product state, and requested language.
- Output: edited prose for pasted text (no explanation except the per-sentence change list for the author's own finished draft); for repo edits, a scoped diff and verification/delivery receipt completing any authorized commit/push steps.

## Durable Context Preflight

See [references/durable-context.md](references/durable-context.md) for scope and redaction rules.

For `/write`: supplied text and current release state override memory. Durable preferences guide brevity and tone but never override editing in place, keeping meaning intact, or omitting unrequested change lists.

## Core Stance

Use the reference catalogs to recognize AI taste, not as checklists to run top to bottom.

- **Over-editing equals under-editing**: leave clear, natural sentences alone. Polish mainly by subtraction (repetition, summary-tone, restated conclusions). On the author's own finished draft, fix only typos, broken syntax, and clear AI tells, returning a per-sentence list of deleted or rewritten sentences for veto.
- **Keep the speaker**: preserve authentic colloquialisms, cadence, emotional intensity, personal convictions, and established series branding (deliberate authorial or genre choices take precedence over defaults; do not require external evidence for a feeling or flatten it into a neutral observation); strip synthetic PR buzzwords and translationese. When uncertain whether a line is real voice or stock rhetoric, keep it. Never invent emotion or turn "what I did" into "what you must do."
- **Match the smell, not the string**: banned-phrase lists are examples, not find-and-replace. Check source material before flagging the author's wording; when restoring copy from git/source, trace to the nearest clean version and restore verbatim rather than picking an older/shorter version or rewriting unrelated paragraphs.

## Pre-flight

1. **Freeze batch scope**: for "latest N" or multi-file batches, lock the exact set and language mirrors and account for each as edited, unchanged (with reason), or unavailable.
2. **Lock audience**: ask only if audience cannot be inferred from the text.
3. **Detect language from the edited text** (not the prompt): Chinese release/social loads `references/write-zh-release-notes.md` + `references/write-zh.md`; Chinese prose loads `references/write-zh.md`; otherwise `references/write-en.md` (bilingual loads both).

## Mode Picker

Default is a line-level edit. Load a mode file only when its row matches:

| Ask | Mode |
|---|---|
| Release note, changelog, update-feed copy | `references/mode-release-notes.md` |
| Maintainer reply on a public issue or PR | `references/mode-public-reply.md` |
| Technical instructions, error text, tool descriptions, wording-only agent instructions (prompt design and code behavior stay outside this mode) | `references/write-technical.md` + language ref |
| Long draft needing structural work | `references/mode-long-form.md` |
| Before/after revision comparison ("is the new one better?") | `references/mode-revision-review.md` |
| EN/CN drift check or mixed Chinese/English copy | `references/write-zh-bilingual.md` |
| Multi-locale product/site/app copy (`本地化文案`, `多语言文案`, `localization copy`, `i18n copy`, runtime catalog, release feed copy) | `references/write-product-localization.md` (+ `write-zh-bilingual.md` if ZH) |
| Document, PDF, or white paper review | [Document Review](#document-review-mode) |
| Disconnected flow (`连贯性`, `flow check`) | Minimal bridge/reorder fix (numbered paragraph list for reviews) |
| Tweet, thread, or launch post | `references/write-zh-release-notes.md` (adapt voice for EN/other projects) |

## Document Review Mode

- **Privacy scan** (applies to any outward post): flag unauthorized sensitive disclosure while preserving identity/experience the author explicitly supplied or already published (job seeking, employer names, and locations alone are not grounds to stop or delete content); resolve uncertainty before exposing, never invent substitutes.
- **Durable-doc scan**: on review reports/scorecards/snapshots, flag dated claims, stale line refs, private paths, and repo-specific commands; recommend extracting stable rules instead.

Mention privacy only when an actionable concern remains.

## Hard Rules

- **Meaning first, style second**: never sacrifice meaning, legitimate product/licensing/risk disclosures, or verbatim attributed quotes/testimonials for style (distinguish any paraphrase from a verbatim quote).
- **No silent restructuring**: edit in place and preserve headings, order, images, links, frontmatter, and example blocks unless asked (except `references/mode-long-form.md`, which proposes structural edits first); list any deletion with its reason.
- **No invented first-person material**: ghostwritten anecdotes, opinions, and imagery must come from supplied material or published author pieces (read 1-2 for baseline voice/length before drafting); fix by subtraction rather than fresh imagery, and ask rather than inventing missing examples.
- **Material gate before drafting long-form**: count real non-obvious material (experience, numbers, quotes, actions, primary sources) before sizing a piece; never pad to hit a word count. If no section carries something non-obvious, ask for the surprising part, research, or ship shorter.
- **Shorter than the first draft wants to be**: match previously accepted length and derive budgets from physical limits (fold lines, single-line slots) up front.
- **Artifact-grounded claims**: base launch, release, product-page, and reply claims on live shipping artifacts, screenshots, or changelogs, never stale memory or plans; do not turn concrete product evidence into generic marketing copy, and compare the draft against the shipping artifact until both agree.
- **No em-dash or en-dash**: never output U+2014 or U+2013 in ZH/EN prose (use commas, periods, colons, or parentheses; hyphen-minus in compounds is fine).
- **Route bundled code/commit asks** to their matching workflow under the same completion ledger; this skill grants no extra write/publish authority.

## Punctuation Gate

Before returning produced or edited text, resolve and run the checker:

```bash
GATE=""
for candidate in \
  "<skill-base-dir>/scripts/check-punctuation.sh" \
  "<skill-base-dir>/skills/write/scripts/check-punctuation.sh"; do
  [ -f "$candidate" ] && GATE="$candidate" && break
done
[ -f "${GATE:-}" ] || { echo "punctuation gate not found under the installed skill base; reinstall Waza" >&2; exit 1; }
bash "$GATE" --lang <zh|en|ja|auto> <file>   # or pipe text via stdin
```

Use the first path for direct/plugin installs and the second for the release ZIP (supports `--fix` and `--lang auto`); fix every finding while preserving meaning, passing explicit `--lang` for mixed-locale or English-dominant text. Quote direction and judgment calls stay with you and the references.

## Gotchas

| What happened | Rule |
|---|---|
| Fixed only the one word flagged as "not my voice" | Sweep the whole text for the same smell class and register |
| Copy-fix batch broke fixed-width fit or restored old defects | Re-review the fix diff on rewritten paragraphs; flag defects in restored text instead of silently re-editing |

## Output

Follow the Outcome Contract. State missing source or verification explicitly.
