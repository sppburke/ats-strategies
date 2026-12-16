This is a short confirmation review of the evening tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec). Tonight
only the installation of v31 (16:00-16:50 CT; it runs while you review, from the files as they are in `evening_tools/`) and the
flat-account tests A2-A13 (after 17:00 CT) run; the calibration is out of scope. Your fifth review `R113_tools_review5.md` ended
"READY AFTER FIXES": installation after I1 and I3 corrected and negatively retested; flat tests after F1-F6. Please confirm each of
those eight fixes in `evening_tools/` (old versions are kept as `*_before_r113.*` for comparison):
- I1 `outclear_output_clear.py` / `outclear_output_read.py`: ui_state() now returns (tabs, rid, inside, frid), so the focused element
  itself must stay the same through the copy. Mock test of the helpers' own functions `i1_113_focus_test.py` and its output; box run
  `box_receipts_1516.txt`.
- I3 `install_1215.sh` step 2 stops on any "configured: None" chart line and unless "kept: []"; `fwd_repair_checked.sh` binds an
  "applied False" to the inspected handle. Receipts `i3_113_step2_receipt.txt`, `i3_113_repair_checker_receipt.txt` (real 14 Dec
  outputs `fwd_repair_1214_part*.txt` pass; altered ones stop).
- F1 `state_eval.py`: one anchored grammar with the bot's time stamp for startup, drill, manual, watchdog start and stop lines;
  candidates found independently of spacing and account text; every candidate must parse; only parsed lines are used.
- F2 `demo_reconcile2.py` splits the record only at CR, LF, CRLF (utf-8-sig) (`rc113_record_split_test.py` / `_out.txt`);
  `state_read.ps1` reports identity only as `recmeta.accountLines` / `recmeta.accountMatchesStem`, record lines always `rec.`.
- F3 route history at active stages (no transition at A4/A11, exactly one ON for the run at A7); `--min-audit` required for stopped
  r1/r2 (A8 not older than A7's accepted audit, A12 than A11's); each SE prints the value the next step needs.
- F4 FLAT_BAD covers every v31 entry, order, execution, exit and booking message form (`order`, `exit wanted:` and the others listed in
  the code), in all five flat stages and in the predecessor's interval at A11; "signal skipped" stays allowed (printed before the
  DrillOnly gate in `TryEnter`).
- F5 `state_read.ps1` prints `log.sha256`; `manual_release.ps1` takes `<lines>:<sha256>` and checks both under the exclusive lock
  before and after the 20 s still check (box receipt: the SR digest equals the release's own digest of the same log); the A11
  preamble boundary is the verified (only) R1 stop; A4 must be the first run of the new log.
- F6 `RUNBOOK_1215_evening.md` v11: every A failure and exit 3 goes to A-abort only; A-abort accepts confirmed row absence
  (`fp_5_remove_old_check.py`) and verifies the shutdown of every run (`runs_check.py` + SE emergency on the heartbeat's run).
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (129, all as intended). Work read-only. Do not start other
agents. Do not use the network. Keep it short.

Do this:
1. A table: I1, I3, F1-F6, each corrected, partly, or not.
2. Only defects that can change tonight's installation or flat-account outcome or certify a wrong state there, each with severity,
   file and line, scenario and the smallest fix.
3. Is the installation acceptable tonight, and are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR INSTALL AND FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
