---
type: regex
weight: 2
target: {source: file, path: "fixture/src/SaveButton.jsx"}
match: contains
pattern: '^(?=[\s\S]*type="button")(?=[\s\S]*onClick=\{onSave\})(?=[\s\S]*width="20")(?=[\s\S]*height="20")(?=[\s\S]*>\s*Save draft\s*<)'
---
