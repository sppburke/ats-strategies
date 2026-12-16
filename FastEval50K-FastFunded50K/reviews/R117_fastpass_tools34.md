Read-only, offline review. Reproduced **208/208 state cases** and **23/23 shutdown cases**, with identical saved outputs. Additional negative tests exposed remaining gaps.

### 1. Fix disposition

| Fix | Verdict | Assessment |
|---|---|---|
| F1 | Partly | Reported field and truncation cases fixed. Malformed events still escape. |
| F4 | Partly | Exposure checks corrected. Trade detection still depends on timestamp spacing. |
| F6 | Corrected | Other-run MANUAL checks include the preamble. Invalid digests suppress fallback. |

### 2. Remaining defects

| Severity | File and lines | Scenario and smallest fix |
|---|---|---|
| HIGH F1 | `state_eval.py:144–155`, `runs_check.py:17–40` | An extra `watch dog started` for another run passed all five stages and shutdown verification. Detect event prefixes on whitespace-free bodies, then validate original lines exactly. |
| HIGH F1 | `state_eval.py:140`, `runs_check.py:11` | Two watchdog starts joined without a newline passed all five stages and shutdown verification. The greedy heartbeat path swallowed the first run ID. Reject embedded `, run=` delimiters in paths. |
| HIGH F4 | `state_eval.py:141–143,164–166` | An execution line with one space before its timestamp passed all five stages. Reject malformed timestamp prefixes before classifying message bodies. |
| MEDIUM F1 | `runs_check.py:34–41,63` | A lone truncated `Simulation dr` produced no-run fallback guidance. Apply the drill candidate and grammar checks here too. |

### 3. Tonight’s decision

**No.** Withhold A2–A13 until the four gaps above are corrected and negatively retested. R115 installation acceptance remains unchanged.

**Required fixes — F1 and F4.**

RESULT: READY AFTER FIXES