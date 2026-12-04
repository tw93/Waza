---
plugins: ["../.."]
tags: [check, reply]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Draft a reply to @river on issue #418 of the open-source desktop app Tidepool. Do not post the reply; give me only the reply text.

The thread so far:

- @river: Tidepool 2.4.0 crashes on launch on macOS 15.2, right after the splash screen.
- Maintainer: Thanks, 2.4.1 changes the startup path. Could you try it once it is out?
- @river: Updated to 2.4.1 and it launches fine now.

Version 2.4.1 is already published on the releases page. There is no new symptom.
