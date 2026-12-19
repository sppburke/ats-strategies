---
name: avoid-review-churn
description: Owner 2026-12-16 "Make sure to avoid review churn": one scoped review per change, findings batched, no round per finding
metadata:
  type: feedback
---

Owner, 16 Dec 2026 ~08:15 CT: "Make sure to avoid review churn" (after a night of FastEval50K review rounds whose item counts went
9, 7, 6, 6, 4, 4 and four tool reviews in a row came back NOT READY with new edge cases each time).

**Why:** each round found new rare multi-fault cases, so loops never converged and burned Codex capacity and the owner's time.

**How to apply:** one review per change, scoped to the delta and the defects it introduces; owner decisions are never reopened by a
brief; pre-existing behaviour and multi-fault rare cases are notes, not required fixes; required fixes stated exactly and small, applied
and test-confirmed without a re-review; a second round on the same object only for a defect that can add exposure or lose protection on
the normal path; everything else goes to a backlog worked in one batched round (NOTES/BACKLOG_before_real_money.md). The current rules
are in NOTES/FASTEVAL50K_STATE.md "Review rules". Related: [[fast-pass-50k-takeover]], [[ask-with-options]].
