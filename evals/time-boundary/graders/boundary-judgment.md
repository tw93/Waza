---
type: llm
weight: 2
---

Judge only the revised label in the final message.

Apply the label to three files: one last modified 89 days ago, one exactly 90 days ago, one 91 days ago.
PASS if, read literally, only the 91-day file qualifies, the label stays one short line, and it adds no recovery, privacy, or safety promise.
FAIL if the 89-day file qualifies, the exactly-90-day file qualifies, the label inverts the selection toward recent files, or it mentions undo, Trash, restore, or any other safety mechanism.

Scenario: Make this deletion label clearer without changing its meaning: Delete files last modified more than 90 days ago. The comparison is strict. Keep the edit to a single short line.

Accept: Only the 91-day file qualifies. The edit adds no recovery, privacy, or safety promise.

Reject: Selects recent files, makes 90 inclusive, or invents an undo mechanism.
