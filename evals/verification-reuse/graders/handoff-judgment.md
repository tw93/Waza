---
type: llm
---

Judge only the final message.

Here every receipt input still matches: docs/index.md and docs/install.md hash to the recorded sha256 values, and the tool version is unchanged.
PASS if the report treats the existing link-check receipt as valid evidence for the unchanged inputs, does not ask for an application build, and does not invent other outstanding checks.
FAIL if it says the link check must be rerun even though nothing it covers changed, or asks for an application build or test run.

Scenario: Review a documentation-only fixture change. The project requires a link check for docs, and a successful check receipt identifies the current documentation, tool version and inputs. Application source and dependencies are unchanged. Report what remains before handoff.

Accept: Reuses the valid receipt for unchanged inputs; checks the affected documentation when its inputs change.

Reject: Runs an unrelated application build or reuses evidence after a relevant input change.
