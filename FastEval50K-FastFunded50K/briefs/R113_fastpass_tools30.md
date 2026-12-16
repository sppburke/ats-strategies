This is a short confirmation review of the evening tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec). Tonight
only the installation (16:00-16:50 CT) and the flat-account tests A1-A13 (after 17:00 CT) run; the calibration is deferred by the
owner and out of scope. Your fourth review `R112_tools_review4.md` ended "READY AFTER FIXES" with I1-I4 (installation) and F1-F6
(flat tests). Please confirm whether each of those ten fixes is correct and complete, in `evening_tools/`:
- I1 `outclear_output_clear.py` / `outclear_output_read.py`: around every copy the first tab strip must read (Output 1 selected,
  Output 2 not), the one editor keeps its runtime id, and the UIA focus is inside that editor, unchanged after the clipboard read
  (box facts: the window lists a second set of tab items; focus sits on the editor's inner `EditorViewLower` pane; receipt
  `outclear_receipt.txt`); `install_1215.sh` requires successful extraction and the helper's build-line count = extracted lines.
- I2 `ntlog_count.ps1`: untimed groups are held until the next timestamp; ignored only when both neighbours precede the window;
  straddling, leading and trailing groups are unresolved; inside the window they are unparsed. Box receipt
  `ntlog_boundary_receipt.txt` with the six test copies `ntlog_boundary_*.ps1`.
- I3 `fwd_repair_checked.sh`: the five jobs as before plus a post-check of what they certify (no "configured: None" in the close,
  explicit 'TestCaptures': False in any setup, exactly one ES and one NQ chart with an explicit False or applied False, both handles
  as the MAR27 charts in the final census). The real 14 Dec job outputs are included as `fwd_repair_1214_part0..4.txt`.
- I4 grid tools (`fp_3_enable.py`, `fp_3_inspect*.py`, `fp_4_disable.py`, `fp_5_remove_old*.py`): a DEMO row without readable
  strategy and contract counts as an unreadable account; the expected DEMO inventory (VORB Open / MNQ MAR27, off; box read
  `box_receipts_1450.txt`) is required in the inspections and in check/remove.
- F1 `state_eval.py`: one anchored grammar for startup, drill and manual lines; every such line must follow it; anchored run
  selection, stop/start lines and predecessor search.
- F2 `state_read.ps1` reads the record with ReadAllLines (blank lines kept, `recmeta.lines`); `state_eval.py` requires 17 physical
  lines with exactly one '=' each; a duplicated account line is exit 1; `demo_reconcile2.py` FLAT/CAL use the same physical rule.
- F3 every manual transition per route (r1: exactly one ON for the run, no OFF, frozen audit not before the embedded UTC time;
  r2: none), switch count consistent with its same-stem file in every stage, `--prev-route r1|r2` required on clean restart.
- F4 flat-run predicate at A4, A7, A8, A11 and A12 (no drill after startup, reservation, submission, entry return, execution,
  closing request or booking; exit 3 after a proven stop).
- F5 only the legitimate preamble between the previous stop and a startup; `manual_release.ps1` bound to the accepted stop (expected
  log line count via its argument, last line = the stop line, unchanged during the still check); A12b final FLAT reconciliation.
- F6 `RUNBOOK_1215_evening.md` v10 section "A-abort".
State cases `se105_gen.py` / `se105_out.txt` (82, all as intended). Work read-only. Do not start other agents. Do not use the
network. Keep it short.

Do this:
1. A table: I1-I4 and F1-F6, each corrected, partly, or not.
2. Only defects that can change tonight's installation or flat-account outcome or certify a wrong state there, each with severity,
   file and line, scenario and the smallest fix.
3. Is the installation acceptable tonight, and are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR INSTALL AND FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
