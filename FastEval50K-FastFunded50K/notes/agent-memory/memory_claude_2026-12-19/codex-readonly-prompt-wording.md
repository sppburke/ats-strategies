---
name: codex-readonly-prompt-wording
description: "Codex agents read \"run nothing on any machine\" as a ban on reading local files; say explicitly which read-only commands are allowed"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-17T03:21:51.439Z
---

When a Codex (multicodex) prompt says "run nothing on any machine" or "read-only: run nothing", Codex Astra refuses even `cat`/`rg`
on local files and returns an empty "blocked" report (I151 and I152 skipped their tests; I164 on 16 Dec 2026 returned UNDETERMINED
after 9k tokens without reading a file).

**Why:** the phrase was meant for the trading box and the VPS, but the agent applies it to its own sandbox shell too; the wasted
round costs a relaunch.
**How to apply:** in every read-only or analysis prompt, write it out: "You MAY and SHOULD run read-only local commands to read the
files (`ls`, `cat`, `sed -n`, `nl`, `grep`, `rg`, `wc`, `head`, `tail`); you must not change any file, run the strategy, its tools or
tests (unless asked), contact any other machine, or start agents." For implementation prompts, also say which offline tests it must
run. Related: [[multicodex-default-only]], [[avoid-review-churn]].
