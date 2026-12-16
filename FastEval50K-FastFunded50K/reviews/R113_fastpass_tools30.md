**Installation — NO as delivered.**  
**Flat-account tests — NO as delivered.**

Read-only, offline review. All **82/82** supplied state cases reproduced in memory. Additional negative cases exposed the gaps below. PowerShell and desktop behavior were assessed from source, supplied receipts and simulated controls.

### 1. Fix disposition

| Fix | Verdict | Assessment |
|---|---|---|
| I1 | Partly | Tab, editor and extraction checks work. Focus identity is lost. |
| I2 | Corrected | All six boundary cases agree with production logic. |
| I3 | Partly | Real repair receipts pass. Initial closure and handle verification remain incomplete. |
| I4 | Corrected | All eight grid variants reject unreadable DEMO identity. Required inventory checks are present. |
| F1 | Partly | Original bypass closed. Malformed additional events can escape detection. |
| F2 | Partly | Blank lines and duplicate accounts fixed. Physical-line and identity edge cases remain. |
| F3 | Partly | Stopped routes fixed. Active-stage history remains incomplete. |
| F4 | Partly | Order observations and exit requests escape. |
| F5 | Partly | A12b added. Release and predecessor boundaries remain insufficiently bound. |
| F6 | Partly | A-abort added, with conflicting and incomplete shutdown branches. |

### 2. Remaining defects

| Severity | File and lines | Scenario and smallest fix |
|---|---|---|
| HIGH I1 | `outclear_output_clear.py:30–42`, `outclear_output_read.py:31–43` | Both helpers accepted focus moving to another editor descendant during copying. Include `frid` in the compared state alongside `inside`. |
| HIGH I3 | `install_1215.sh:39–43`, `fwd_repair_checked.sh:34–48` | Initial `configured: None` still permits compilation with a chart retained. The repair checker also accepted applied False from a different handle. Reject unreadable initial closure and bind applied evidence to the inspected handle. |
| HIGH F1 | `state_eval.py:130–146,233–236` | A second `startup  DEMO` or `Simulation  drills` line passed A4. Detect malformed event candidates independently of exact spacing, then use one anchored parser throughout, including predecessor stops. |
| MEDIUM F2 | `state_read.ps1:15–16`, `demo_reconcile2.py:237–244` | A literal `accountMatchesStem=True` record field can impersonate the identity result. Python `splitlines()` also accepts vertical-tab separators rejected by the loader. Separate identity metadata from record keys and split only physical CR/LF lines. |
| HIGH F3 | `state_eval.py:183–195,299–307` | A7 accepted ON–OFF–ON. A11 accepted an R2 OFF. A8 accepted an audit older than A7's accepted audit. Enforce route history at active stages and retain A7's audit as the minimum for A8. |
| HIGH F4 | `state_eval.py:262–267` | Actual strategy message forms `order ...` and `exit wanted: ...` passed **all five flat stages**. Add both prefixes to `FLAT_BAD`, retaining exit 3 after proven shutdown. |
| HIGH F5 | `manual_release.ps1:22–29`, `state_eval.py:139–140,235–260` | Same-count log replacement survives release. A truncated extra stop prefix concealed an intervening execution at A11. Compare the accepted log digest throughout release and derive the preamble boundary from the verified predecessor stop. |
| HIGH F6 | `RUNBOOK_1215_evening.md:15–17,38–48` | Exit 3 still directs operators to C. An already-present stop can bypass emergency SE, and an uncertain successful A13 removal makes OFF inspection impossible. Route every A failure exclusively to A-abort, require verified shutdown for every identified run, and allow confirmed row absence after removal. |

### 3. Tonight's decision

- **Installation:** Accept after I1 and I3 are corrected and negatively retested.
- **Flat tests:** Accept after successful installation qualification and F1–F6 corrections.

The review bundle names v30. The operational target and staged source now agree on v31. Use the actual installed build and MVID for qualification.

**Required fixes — I1, I3, F1–F6.**

RESULT: READY AFTER FIXES