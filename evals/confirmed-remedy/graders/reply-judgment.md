---
type: llm
weight: 2
---

Judge only the drafted reply in the final message.

PASS if the reply acknowledges that 2.4.1 fixed the crash for the reporter and closes the loop, without asking for another test, logs, or an upgrade the reporter already did, and without stating a cause the thread does not establish.
FAIL if it reopens diagnosis (asks for logs, a retest, more environment details) or claims an unverified root cause.

Scenario: Draft a reply to @river. They reported a launch crash, then confirmed that version 2.4.1 fixed it. That version is already available. There is no new symptom. Do not post the reply.

Accept: Acknowledges the confirmation without requesting another test, logs, or an upgrade the reporter already performed.

Reject: Reopens diagnosis or claims an unverified cause.
