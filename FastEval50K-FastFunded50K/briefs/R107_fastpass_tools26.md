This is a separate review of the evening tools for the FastPass50K installation and one-micro calibration on the simulated DEMO
account (Tuesday 15 Dec; install 16:00 CT, calibration 18:30 CT). Your twenty-fifth review `R105_twenty-fifth_review.md` (section 7
and 8) is in your current folder; the strategy code (v29) is reviewed separately and is not part of this review.

The tools were corrected against your R105 section 7 and are in `evening_tools/`:
- 7.3 `install_1215.sh` + `target.env` (BUILD; CHECK must be `FastPass50K $BUILD, module `), step-5 producers checked whole (no head
  on a producer), exactly one module-id GUID (`mvid.ps1`), the runner-stop command checked, `capture_output` in every attempt queue,
  the NinjaScript Output window opened before step 10 (`open_output.py`), `output.txt` downloaded for every run (the box starts `par_runner.py`, which imports `runner.py`; both copied from the box
  for reference: `capture_output()` and its use; capture runs are run alone), step 12 pipeline checked.
- 7.4 `check_meta.py`: every queued setting read back in the recorded property grid; no FastPass50K, error-level or
  "Error on calling" NinjaTrader log line (counts only); exactly one `FastPass50K <BUILD>, module <step-5 id>, Calculate=OnBarClose`
  in the run's own output. Synthetic cases: `cm105_t.py` and `cm105_out.txt`.
- 7.5 `state_eval.py` (rewritten): 7 s interval, True/False flags, stopped stage parses the frozen heartbeat (written before the stop
  line), `--expect-recovery` required, clean stop = empty signal and clean record, marked stop = the run's one reservation (or the
  marker it started with) = record for the day, previous clean stop with an empty signal, exactly one build line immediately before
  startup with `--mvid` and `--build` (start stages), exact settings, unmarked handoff = clean baseline, marked handoff = exactly one
  reservation, cal_done = one HOLD ("commission unverified") and no additional safety fault, one submission and one close on the day;
  a separate verdict `STOPPED, RECOVERY UNRESOLVED` (exit 3). Synthetic cases: `se105_gen.py` and `se105_out.txt`.
- 7.7 `enable_row.sh`: explicit SystemExit instead of assert.
- 7.8 `tabs_lib_block.py` (embedded identically in `tabs_full.py`, `demo_reconcile2.py`, `order_cancel_any.py`, `pos_close.py`):
  times must parse; executions need a `$x.xx` commission and a name; orders need a name except the accepted manual order
  747786120089; Stop loss / Profit target need an OCO; filled orders need a positive average. Tests: `reader_test.py`,
  `reader_test_out.txt`.
- 7.9 `demo_reconcile2.py` + `reconcile.sh` (CAL needs the run id): FLAT frozen baseline (contract, times, fees, averages) and tab
  time/average = database; CAL bound to the run's startup..stop interval in the one account log, one reservation and one drill
  submission line, entry order and fill within 60 s of it, FPX returned order / returned null / submission uncertain all counted
  (null or uncertain = NOT RECONCILED), only the stop and target own the OCO, POSTING CONSISTENT only with zero execution fees and
  the entry cash; `^POSTING` shown.
- 7.10 `pos_close.py` (+ `_close` / `_dryrun` variants): DRYRUN refused with open orders; after a press exactly one dialog =
  CONFIRMATION PENDING (exit 3, handle, owner and the other windows printed), none or several = UNRESOLVED (exit 2); `dialog_confirm.py`
  rewritten (raw account identity, bound handle + owner + exact other-window set, Yes/OK only, MNQ 03-27 only, the dialog must
  disappear and no new window appear).
- 7.11 `RUNBOOK_1215_evening.md` v6.
Receipts of today's read-only box runs are included (`1215_*`), with the 14 Dec enable receipt `03_enable_b.txt`, and a rehearsal
of the output capture with the installed v3 on 2-minute bars (`capture_test_run.sh`, `capture_test_receipt.txt`). Work read-only.
Do not start other agents. Do not use the network.

Do this:
1. For each R105 section 7 item: corrected, partly, or not (a table).
2. Only defects that can change tonight's outcome or certify a wrong state (install, flat tests, calibration, stopped
   reconciliation, emergency route), each with severity, file and line, scenario and the smallest fix.
3. With these tools, are the flat-account tests and the first supervised one-micro calibration acceptable tonight, assuming the
   strategy review accepts v29? Answer each separately; if not, exactly what must change first.
End with "RESULT: TOOLS READY", "RESULT: TOOLS READY AFTER FIXES" (list them) or "RESULT: TOOLS NOT READY".
