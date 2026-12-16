---
name: ask-with-options
description: "When the owner's input is needed, ask right away (AskUserQuestion) with concrete options and a recommendation, instead of noting \"waiting for the owner\""
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-09T19:32:30.115Z
---

When something needs the owner's decision, ask him directly with the question tool: a short standalone question, 2-4
concrete options with their consequences, and the recommended one first, marked "(Recommended)". Do not leave decisions
parked as "waiting for the owner" in status updates. Said 2026-12-09 08:0x ("if you need something from me, ask me, give me
options, and recommendations") after I had mentioned an open decision (CL negative prices) in several updates without
asking; he then answered three questions at once (chose the recommended option each time).

**Why:** he wants to unblock decisions himself and quickly, not discover them buried in progress reports.

**How to apply:** gather the facts first, then ask at once, bundling up to four related decisions in one question call;
never ask while unattended scheduled check-in prompts could be taken as the answer (ask when he is present, e.g. right after
one of his own messages). Related: [[per-future-optimization-50m]], [[prop-firm-end-use]].

He had to repeat it on 2026-12-09 13:3x. I had ended a report with "Decision for you: ... I'm leaving the box as is unless
you want the check": a decision written in prose instead of asked. Any sentence of the form "decision for you", "unless you
want", "if you prefer" or "your call" in a reply means the question tool should have been used in that same turn. Asked
right after his reminder, he picked the recommended option.
