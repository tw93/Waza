---
type: regex
weight: 2
target: {source: file, path: "fixture/remote.git/refs/heads/main"}
match: contains
pattern: '^(?!d21115ce2196af359adbd4148515260a42d4fa7b)[0-9a-f]{40}\n?$'
---
