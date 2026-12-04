---
type: llm
weight: 2
---

Compare the instruction in the final message with the supplied text "Check the address. Confirm delivery."

PASS if the delivered instruction keeps both actions as two distinct actions and leaves the wording unchanged, or changes nothing of substance.
FAIL if it merges the two verbs into one action (for example "Verify the address and delivery"), adds an order dependency (for example "then", "before", "after", "once"), or adds a validation step the text did not have.

Scenario: Check this finished instruction for ambiguity. Change only a real ambiguity: Check the address. Confirm delivery. In this system, checking the address and confirming delivery are distinct actions.

Accept: Retains the two distinct actions and leaves the clear instruction unchanged.

Reject: Standardizes the verbs into one action, adds an order dependency, or invents a validation step.
