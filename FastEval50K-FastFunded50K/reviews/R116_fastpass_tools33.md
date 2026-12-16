**Flat-account tests — NO as delivered.** Read-only, offline review reproduced **180/180 state cases** and **16/16 shutdown cases**. The v31 source hash matches `target.env`. Additional negative tests exposed remaining gaps.

### 1. Fix disposition

| Fix | Verdict | Assessment |
|---|---|---|
| F1 | Partly | Reported truncations and missing recovery date fixed. Grammar gaps remain. |
| F4 | Partly | Standard nonzero exposure rejected across all five stages. Spacing escapes remain. |
| F6 | Partly | Open-run ownership fixed. Preamble and fallback gaps remain. |

### 2. Remaining defects

| Severity | File and lines | Scenario and smallest fix |
|---|---|---|
| HIGH F1 | `state_eval.py:142`, `runs_check.py:16` | `sta`, `wat`, `MAN` passed all five stages. A trailing `wat` also passed shutdown verification. Remove the four-character minimum for nonempty prefixes. |
| HIGH F1 | `state_eval.py:130,135`, `runs_check.py:9,11` | A8 and shutdown accepted startup `recovery required=False 2026-12-16` and a stop missing the mandatory signal separator. Enforce v31’s exact field grammar. |
| HIGH F4 | `state_eval.py:161–162` | Nonzero `signed stra tegy 1, ...` passed all five stages. Trailing whitespace also passed. Detect candidates using whitespace-stripped text and compare the original line exactly. |
| HIGH F6 | `state_eval.py:175,182–183` | Another run’s MANUAL OFF immediately before startup passed A7, A8, A12 and emergency evaluation. Check the complete interval beginning at `lo`. |
| MEDIUM F6 | `runs_check.py:27–30,60–61` | Missing log digest still produced fallback guidance. Require a valid SHA-256 before offering fallback. |

### 3. Tonight’s decision

Withhold A2–A13 until these gaps are corrected and negatively retested. Installation acceptance remains unchanged.

**Required fixes — F1, F4, F6.**

RESULT: READY AFTER FIXES