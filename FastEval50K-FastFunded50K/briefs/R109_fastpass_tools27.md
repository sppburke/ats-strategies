This is your second review of the evening tools for the FastPass50K installation and one-micro calibration on the simulated DEMO
account (Tuesday 15 Dec; install 16:00 CT, flat tests after 17:00 CT, calibration 18:30 CT). Your first tools review is
`R107_tools_review.md` in your current folder (RESULT: TOOLS NOT READY, items 2.1-2.12); `R105_twenty-fifth_review.md` sections 7-8
are the earlier requirements. The strategy code is reviewed separately and is not part of this review.

The tools were corrected against your R107 items and are in `evening_tools/` (the previous versions as `*.before_r107` where useful):
- 2.1 `outclear_output_clear.py` (run before every Analyzer attempt: the Output 1 tab is cleared with its Clear menu item and the
  copied-back text must hold no line starting "FastPass50K v"; box receipt `outclear_receipt.txt`); `install_1215.sh` requires
  `OUTPUT CLEARED` before each attempt and, as before, exactly one `FastPass50K <BUILD>, module <step-5 id>, Calculate=OnBarClose`
  in the run's own output.
- 2.2 `ntlog_count.ps1`: every NinjaTrader log file of the day, the complete unfiltered window since one minute before the runner
  start, counts only (relevant = names FastPass50K and level 3 or "rror|xception"); the installer requires `log acquired: True` and
  `relevant error lines: 0` after each attempt. Receipt `ntlog_count_receipt.txt`.
- 2.3 `install_1215.sh`: step 4, 7 and 8 statuses (the forward repair returns 3 when it dismissed rollover warnings), both
  comparisons by exit code with fresh receipts, step 12 = a fresh `reconcile.sh ACCOUNT` (new account-only mode of
  `demo_reconcile2.py`) and then `12_state_aside.py` (moves exactly the selected account's old-format record and log).
- 2.4/2.5 `state_eval.py`, `state_read.ps1` (compacted: the encoded command line limit was hit), synthetic cases `se105_gen.py`,
  `se105_out.txt` (47 cases).
- 2.6 `tabs_lib_block.py` (embedded identically in its four users), tests `reader_test.py`, `reader_test_out.txt`.
- 2.7-2.10 `demo_reconcile2.py` (CAL rewritten) + `reconcile.sh`; local harness `rc107_harness.py`, `rc107_out.txt` (18 cases).
- 2.11 `pos_close.py` (+ variants): uncertain before the press; `dialog_confirm.py` is not used tonight (runbook C4).
- 2.12 `RUNBOOK_1215_evening.md` v7.
Box receipts of today's read-only runs are included (`1215_*`). Work read-only. Do not start other agents. Do not use the network.

Do this:
1. For each R107 item 2.1-2.12: corrected, partly, or not (a table).
2. Only defects that can change tonight's outcome or certify a wrong state (install, flat tests, calibration, stopped
   reconciliation, emergency route), each with severity, file and line, scenario and the smallest fix.
3. With these tools: is the installation acceptable, are the flat-account tests acceptable, and is the first supervised
   one-micro calibration acceptable tonight, assuming the strategy review accepts the build? Answer each separately; if not,
   exactly what must change first.
End with "RESULT: TOOLS READY", "RESULT: TOOLS READY AFTER FIXES" (list them) or "RESULT: TOOLS NOT READY".
