| Fix | Verdict |
|---|---|
| F1 | Partly |
| F4 | Partly |

Read-only, offline review reproduced **218/218 state cases** and **27/27 shutdown cases**, with identical saved outputs. All four R117 examples are corrected.

### Remaining defects

| Severity | File and lines | Scenario and smallest fix |
|---|---|---|
| HIGH F1 | `log_grammar.py:12` | A heartbeat path beginning `, run=<R9> watchdog started, heartbeat ...` concealed R9. All five stages and shutdown verification passed. Apply the delimiter exclusion to the first path character too. |
| HIGH F1 | `log_grammar.py:10,40` | An impossible stop timestamp `99:99:99.000` certified `ALL RUNS STOPPED` without a heartbeat. Validate timestamp values using `datetime.strptime`. |
| HIGH F1 | `state_eval.py:148–152` | An orphan watchdog start immediately before the current startup passed A7, A8 and A12. Check watchdog ownership from `lo`, including the preamble. |
| HIGH F4 | `log_grammar.py:44–52` | All five stages accepted `reconnect ... matching executions 2, replay completion unverified, manual reconciliation required`. v31 emits this only during an active entry (`FastPass50K_v31.cs:4290–4298,4338,4535–4536`). Add `reconnect` to `BAD`. |

### Tonight’s decision

**No.** Withhold A2–A13 until these four gaps are corrected and negatively retested. R115 installation acceptance remains unchanged.

**Required fixes — F1 and F4.**

RESULT: READY AFTER FIXES