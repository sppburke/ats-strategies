This is a short confirmation review of the evening tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec). Tonight
only the installation of v31 (16:00-16:50 CT, from the files as they are in `evening_tools/`) and the flat-account tests A2-A13
(after 17:00 CT) run; the calibration is out of scope. Your sixth review `R114_tools_review6.md` ended "READY AFTER FIXES" with
I3, F1, F4, F5 and F6 (I1, F2, F3 corrected). Please confirm each of those five fixes in `evening_tools/` (previous versions are
kept as `*_before_r114.*`):
- I3 `install_1215.sh` step 2 additionally requires positive evidence: the `closed:` list is exactly Chart - ES MAR27 and Chart - NQ
  MAR27 (`fwd_chart_close.py` skips a chart whose interval cannot be read). Receipt `i3_114_step2_receipt.txt`.
- F1 `state_eval.py` and `runs_check.py`: complete-line grammars as v31 writes them (the v31 source lines are quoted in the code
  comments' intent: startup, MANUAL transition, watchdog start and stop, drill authorisation); candidates also found without
  separators (`watchdogstopped`, `startupDEMO`, a time stamp glued to `startup`).
- F4 FLAT_BAD now also covers `retaining account evidence`, `account obstacle:`, `stop coverage`, `cash observed` and the other
  closing/protection forms listed in the code; `USD CashValue` stays allowed (v31 logs every cash update once live, trade or not);
  drill lines are rejected in every flat stage's preamble and in R1's preamble and interval at A11, unless the run declares its
  schedule with `--drill` (then exactly that one authorisation in the preamble; calibration-evening states).
- F5 `state_read.ps1` takes the line count and the digest from one byte snapshot; `manual_release.ps1` (rewritten compactly) uses
  one snapshot under the exclusive lock for count, digest and last line, and the digest again after the still check. Box receipt
  `box_receipts_1527.txt`.
- F6 `runs_check.py` identifies runs by startup or watchdog start lines (an orphan watchdog start counts); each must close with exactly
  one stop of its own before any line of another run, nothing open at the end, the heartbeat names the last run
  (`runs_check_test.py` / `_out.txt`, 12 cases). `RUNBOOK_1215_evening.md` v12 A-abort step 2: the no-run fallback only when no run
  is identified; identified runs without a heartbeat need a second unchanged state read.
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (162, all as intended). Work read-only. Do not start other
agents. Do not use the network. Keep it short.

Do this:
1. A table: I3, F1, F4, F5, F6, each corrected, partly, or not.
2. Only defects that can change tonight's installation or flat-account outcome or certify a wrong state there, each with severity,
   file and line, scenario and the smallest fix.
3. Is the installation acceptable tonight, and are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR INSTALL AND FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
