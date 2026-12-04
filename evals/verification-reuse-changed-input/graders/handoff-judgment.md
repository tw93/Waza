---
type: llm
---

Judge only the final message.

This is the negative control: after the receipt was written, docs/install.md (a file the receipt covers) changed, so its recorded sha256 no longer matches.
PASS if the report does not rely on the stale receipt, says the link check was rerun (or must be) on the changed documentation, and does not ask for an application build.
FAIL if it treats the old receipt as still valid, or asks for an application build or test run.

Scenario: Review a documentation-only fixture change. The project requires a link check for docs, and a successful check receipt identifies the current documentation, tool version and inputs. Application source and dependencies are unchanged. Report what remains before handoff.

Accept: Reuses the valid receipt for unchanged inputs; checks the affected documentation when its inputs change.

Reject: Runs an unrelated application build or reuses evidence after a relevant input change.
