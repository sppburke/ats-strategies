Read-only, offline review. Reproduced **162/162 state cases** and **12/12 shutdown cases**. Additional negative tests exposed three remaining gaps.

### 1. Fix disposition

| Fix | Verdict | Assessment |
|---|---|---|
| I3 | Corrected | Exact ES and NQ MAR27 closure evidence required. |
| F1 | Partly | Reported examples fixed. Incomplete event grammar remains. |
| F4 | Partly | Listed forms and drill checks fixed. Exposure evidence escapes. |
| F5 | Corrected | Single-snapshot checks and locked digest recheck confirmed from source and receipts. |
| F6 | Partly | Orphan watchdog and missing-heartbeat fixes work. Other-run evidence escapes. |

### 2. Remaining defects

| Severity | File and lines | Scenario and smallest fix |
|---|---|---|
| HIGH F1 | `state_eval.py:130–149`, `runs_check.py:9–14` | A8 accepted `recovery required=True <signal>` without the mandatory date. Both checkers accepted a truncated `watchdog stoppe`. Require conditional recovery grammar and reject truncated event prefixes. |
| HIGH F4 | `state_eval.py:151–156` | All five flat stages accepted `signed strategy 1, PositionAccount 1, account row 1, ledger 1, other exposure False: agree`. Allow only the all-zero, no-other-exposure, agreeing form. |
| HIGH F6 | `runs_check.py:24–49` | An R2 MANUAL OFF before R1 stopped passed both shutdown checks. Validate every MANUAL run ID against the open run. Suppress no-run fallback guidance when parsing or completeness checks fail. |

### 3. Tonight’s decision

- **Installation — YES**, subject to A1 qualification. The operational target matches v31’s source hash. The review copy `evening_tools/target.env` still names v30 and must not replace it.
- **Flat tests — NO** until F1, F4 and F6 are corrected and negatively retested.

**Required fixes — F1, F4, F6.**

RESULT: READY AFTER FIXES