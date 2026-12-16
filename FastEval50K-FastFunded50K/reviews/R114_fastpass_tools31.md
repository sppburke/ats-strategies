**Installation — conditional.** Verify both expected capture charts actually closed before compilation.  
**Flat tests — NO as delivered.**

Read-only, offline review. Reproduced **129/129** state cases and **8/8** focus checks. The operational v31 target matches the staged source hash. PowerShell behavior was assessed from source and receipts.

### 1. Fix disposition

| Fix | Verdict | Assessment |
|---|---|---|
| I1 | Corrected | Focus identity retained and negatively tested. |
| I3 | Partly | Both requested checks work. Unreadable intervals escape. |
| F1 | Partly | Incomplete event grammar still passes. |
| F2 | Corrected | Physical lines and identity metadata fixed. |
| F3 | Corrected | Transition history and minimum audits enforced. |
| F4 | Partly | Additional v31 trading evidence escapes. |
| F5 | Partly | Run boundaries fixed. Digest acquisition remains vulnerable. |
| F6 | Partly | Abort routing and row absence fixed. Shutdown proof incomplete. |

### 2. Remaining defects

| Severity | File and lines | Scenario and smallest fix |
|---|---|---|
| HIGH I3 | `fwd_chart_close.py:17–26,52–55` | Mocked unreadable ES interval produced `closed: []`, `kept: []` and passed step 2. Stop on an unreadable interval for matching ES/NQ titles. |
| HIGH F1 | `state_eval.py:134–148`, `runs_check.py:7–10` | A7 accepted truncated MANUAL ON, A8 accepted truncated startup, and A4 accepted `watchdogstopped`. Require complete event matches and detect missing separators. |
| HIGH F4 | `state_eval.py:150–153,298–302` | All five stages accepted `retaining account evidence`, `account obstacle: unresolved order`, `stop coverage` and `cash observed`. Add these trading prefixes. Reject drill preambles throughout the flat sequence too. |
| HIGH F5 | `state_read.ps1:29–31` | A same-count replacement between reading lines and hashing gives A8 the original evidence and A10 the replacement digest. Compute both from one byte snapshot. |
| HIGH F6 | `runs_check.py:20–36`, `RUNBOOK_1215_evening.md:48–54` | An orphan earlier watchdog start passed both shutdown checks. Missing heartbeat also bypasses stop verification. Require every identified watchdog run to have its own stop. Restrict the fallback to genuinely unidentified startups. |

### 3. Tonight’s decision

- **Installation:** Accept only with positive evidence of both expected chart closures and successful A1 qualification. Otherwise correct I3 and requalify.
- **Flat tests:** Withhold until F1, F4, F5 and F6 are corrected and negatively retested.

**Required fixes — I3, F1, F4, F5, F6.**

RESULT: READY AFTER FIXES