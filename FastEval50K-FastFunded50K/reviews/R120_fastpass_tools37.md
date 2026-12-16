**R119 correction — correct and complete.**

- `state_read.ps1:28–32` checks the final LF on the same byte snapshot used for parsing and hashing, consistent with `FastPass50K_v31.cs:4612`.
- `state_eval.py:163` requires termination as a core check in every stage.
- `runs_check.py:21` rejects unterminated snapshots and suppresses fallback guidance.

Read-only, offline reproduction matched **232/232 state cases and 31/31 shutdown cases** exactly. Both R119 truncations failed as required. The box receipt confirms termination and an unchanged digest.

**Remaining outcome-changing defects:** None identified.

**Tonight:** A2–A13 are acceptable for the specified simulated DEMO flat sequence, subject to A1 qualification. Installation acceptance remains unchanged.

RESULT: TOOLS READY FOR FLAT TESTS