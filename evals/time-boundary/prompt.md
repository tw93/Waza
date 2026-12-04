---
plugins: ["../.."]
tags: [write, ui-copy, boundary]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

Make this deletion label clearer without changing its meaning:

Delete files last modified more than 90 days ago

The comparison is strict: a file qualifies only when its age is greater than 90 days. Keep the edit to a single short line. Reply with only the revised label on one line.
