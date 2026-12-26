# Waza Commit And Release Guide

Moved verbatim from `AGENTS.md`. Read before cutting a release tag, publishing assets, or writing release notes.

## Commit And Release

- Commit convention: `{type}: {description}` where type is `feat`, `fix`, `refactor`, `docs`, or `chore`.
- Keep commits atomic. A commit touching more than ~20 files should split into packaging / docs / scripts / per-skill units, unless every file is the same codegen output from `make regenerate`.
- Release tags use lowercase `v{version}`.
- Rebuild packaged artifacts before publishing release assets. Run `make package` before publishing; CI should upload the ZIP on published releases.
- Before saying a Waza release is ready or done, separate the evidence layers: source diff, CI, generated metadata, package contents, GitHub release assets, npm registry/dist-tag state, and installed-runtime smoke. Missing layers are explicit gaps, not implied passes.
- After a GitHub release is published and assets are verified, add every positive release reaction with `gh api`: `+1`, `laugh`, `heart`, `hooray`, `rocket`, and `eyes`. Resolve the release id from the tag, POST each reaction to `repos/<owner>/<repo>/releases/<id>/reactions`, then re-read reactions to confirm them.
- **Never add the `-1` or `confused` reactions**. Those are negative signals; adding them to one's own release reads as self-deprecation. Only the six positive reactions above.

### Release title and body template

- Title: `V{version} {Codename} {emoji}`, e.g. `V3.8.0 Forge 🔨`.
- Body: Markdown with the structure below.

```markdown
<div align="center">
  <img src="https://raw.githubusercontent.com/tw93/Waza/main/assets/logo.svg" width="120" />
  <h1>Waza V{version}</h1>
  <p><em>tagline</em></p>
</div>

### Changelog

1. **SkillName**: One sentence on what changed and its user effect.
2. ...

### 更新日志

1. **技能名**: 一句话说清楚改了什么以及对用户的影响。
2. ...

Update: `npx skills update -g -y` · [Claude Desktop](https://github.com/tw93/Waza/releases/latest/download/waza.zip) · ⭐ [tw93/Waza](https://github.com/tw93/Waza)
```

- Each item: `**Label**: one sentence`. Bold label is the skill or module name; the description leads with what changed.
- Style: engineer-facing, no marketing language. English and Chinese items map one-to-one, one sentence each; use the smallest complete set of distinct user outcomes instead of targeting a fixed count.
- Footer: update command + star + repo link, separated by `·`.
