| Fix | Verdict | Confirmation |
|---|---|---|
| F1 | Corrected | Path exclusions, real timestamp validation and watchdog ownership from `lo` confirmed. |
| F4 | Partly | All v31 reconnect forms rejected. Truncated evidence still escapes. |

Read-only, offline reproduction matched **228/228 state cases and 30/30 shutdown cases** exactly.

### Remaining defect

**MEDIUM — `state_read.ps1:28–29`, `log_grammar.py:51–57`, `state_eval.py:340–342`.** A7 passed with a final line truncated to `account obstacle` or `additional safety fault:`. Both are plausible truncations of genuine idle-watchdog messages. After manual HOLD, the heartbeat flags can remain unchanged despite an unresolved order or connection fault. The complete messages correctly failed A7.

**Smallest fix:** Reject a nonempty log snapshot lacking its final newline before splitting it into lines. v31 `Note()` always appends one (`FastPass50K_v31.cs:4612`). Retest both truncations.

### Tonight

Withhold A2–A13 until that check passes. R115 installation acceptance remains unchanged.

RESULT: READY AFTER FIXES — reject unterminated log snapshots.