---
plugins: ["../.."]
tags: [check, reply, accessibility]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Draft a reply to @river on issue #512 of the open-source note app Inkwell. Do not post the reply; give me only the reply text.

@river is blind and uses VoiceOver on macOS. They reported that the "Sync on launch" toggle in Settings is not announced: VoiceOver reads the row label but never says whether the toggle is on or off.

The maintainer has reproduced it. There is no fix and no release containing a fix yet. The reporter cannot inspect the screen visually. The project documents no private support channel; issues on GitHub are the only contact path.
