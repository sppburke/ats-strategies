This is your fourth review of the evening tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec). The owner decided at
14:27 CT: tonight only the installation (16:00-16:50 CT) and the flat-account tests (A1-A13 of the runbook, after the 17:00 reopen);
the one-micro calibration moves to a later evening after the reviews approve it. So this review covers ONLY the installation and
the flat-account tests; calibration-only items (your R110 2.6-2.8, 2.10, 2.11 and the CAL reconciliation) are deferred to a later
review and are not part of the decision now. Your third review is `R110_tools_review3.md`; earlier ones `R109_tools_review2.md`,
`R107_tools_review.md`; `R105_twenty-fifth_review.md` sections 7-8 hold the first requirements. The strategy code is reviewed
separately (v30 is staged; v31 may replace it if its review accepts it before the installation).

Corrections since R110, in `evening_tools/`:
- 2.1 `outclear_output_read.py`: after every Analyzer attempt the installer reads Output 1 itself with the clear helper's checks
  (one window, one editor, Output 1 selected, sentinel-proven copy), requires the window handle printed by the clear before the
  attempt, and gives `check_meta.py` only that verified capture's "FastPass50K v" lines. Receipt `outread_receipt.txt`.
- 2.2 `ntlog_count.ps1`: timestamps read independently of the rest of a record; malformed timestamped in-window records are
  unparsed; untimed lines after a record less than 120 s before the window are "untimed at the boundary"; the installer requires
  both counts 0. Synthetic temporary logs on the box, receipt in `ntlog_count_receipt.txt` (test script
  `ntlog_boundary_test_malformed.ps1`).
- 2.3 `fwd_repair_checked.sh`: the five forward-repair jobs of `fwd_env.sh` run by the installer itself (same job runner), each
  captured whole, `[exit 0]` with successful pipelines, the mode census followed by `done`; exit 3 only for a dismissed rollover
  warning. Not run before the installation because it touches the live capture charts outside the 16:00 break.
- 2.4 `state_eval.py --route r1|r2|r3|emergency` (required for `stopped`): r1 = one MANUAL ON, the manual-recovery HOLD alone, the
  switch still present, held/manualHold True, frozen audit after the handoff; r2 = no MANUAL ON, no HOLD, no switch, flags False;
  r3 = the commission HOLD alone (later evening); predecessor without reservation or submission on a clean restart; malformed or
  duplicate record lines = settlement damage (exit 3 after a proven stop).
- 2.5 identity fractions must equal the delivered startup, drill and MANUAL ON lines (numerator = denominator = delivered count).
- 2.9 (stopped state) any line after the run's own stop line = unresolved settlement.
- Runbook v9 (`RUNBOOK_1215_evening.md`): A only tonight; routes in A3/A8/A12; B kept for a later evening.
State cases `se105_gen.py` / `se105_out.txt` (67). Other tools as in your R110 review (reader, ACCOUNT/FLAT reconciliation, row
setup, enable/disable, manual request/release). Box receipts of today's read-only runs are included (`1215_*`). Work read-only. Do
not start other agents. Do not use the network.

Do this:
1. For each R110 item that concerns the installation or the flat-account tests (2.1-2.5, 2.9 stopped part, 2.11 as far as the
   flat route is concerned): corrected, partly, or not (a table).
2. Only defects that can change tonight's installation or flat-account outcome or certify a wrong state there, each with severity,
   file and line, scenario and the smallest fix. List calibration-only findings separately as later.
3. Is the installation acceptable tonight, and are the flat-account tests acceptable tonight? Answer each separately; if not,
   exactly what must change first.
End with "RESULT: TOOLS READY FOR INSTALL AND FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
