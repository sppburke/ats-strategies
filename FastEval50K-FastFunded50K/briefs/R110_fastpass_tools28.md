This is your third review of the evening tools for the FastPass50K installation and one-micro calibration on the simulated DEMO
account (Tuesday 15 Dec; install 16:00-16:50 CT, flat tests after 17:00 CT, calibration 18:30 CT). Your second tools review is
`R109_tools_review2.md` in your current folder (RESULT: TOOLS NOT READY, items 2.1-2.12); the first is `R107_tools_review.md`;
`R105_twenty-fifth_review.md` sections 7-8 hold the earlier requirements. The strategy code is reviewed separately and is not part
of this review.

The tools were corrected against your R109 items and are in `evening_tools/`:
- 2.1 `outclear_output_clear.py`: exactly one NinjaScript Output window and one output editor (the runner's first window, first
  editor), Output 1 selected and verified selected, every copy proven by a fresh clipboard sentinel it must replace, the cleared
  text shorter and free of "FastPass50K v" lines. Stale-line removal was exercised with a real FastPass50K line on the box
  (`outclear_test_stale.sh`, test variant `outclear_output_clear_test_any.py`, receipt `outclear_receipt.txt`).
- 2.2 `ntlog_count.ps1`: per-file counts, maxima reported (the two day files are copies), unparsed lines inside the window counted;
  the installer requires `unparsed lines in the window: 0` too. Receipt `ntlog_count_receipt.txt`.
- 2.3 `install_1215.sh`: every forward-repair job ending checked in the repair log (5 x `[exit 0]`, or with dismissed rollover
  warnings at least 4, all `[exit 0]`, plus the warning line; `fwd_env.sh` and `fwd_chart_mode.py` included for reference); the
  heartbeat preflight output is used only after the command completed; Analyzer progress only from completed reads.
- 2.4 `12_state_aside.py`: exactly the documented v3 pair (`12_v3_log_tail.txt`): the 51-byte four-key record and the 607-byte
  six-line log, no BOM, both destinations checked before either move. Its check-only variant passed on the real files
  (`12_state_aside_check_receipt.txt`).
- 2.5 / 2.6 `state_eval.py`, `state_read.ps1`: HOLD history per route (handoff = the manual-recovery HOLD alone; clean stop without
  handoff = no HOLD; calibration = the commission HOLD alone; never an additional safety fault), frozen held/manualHold = the run's
  history, previous run's history on a clean restart, active samples after the run's own watchdog start, damaged record fields after
  a proven stop = exit 3, full-log reads only, the exact switch path compared on the box (PowerShell predicate test
  `ps_switch_path_test.ps1` + receipt). Synthetic cases `se105_gen.py`, `se105_out.txt` (56).
- 2.7 `tabs_lib_block.py` (embedded identically in its four users): blank or padded account fields rejected before any filtering,
  well-formed order/execution IDs; `demo_reconcile2.py`: well-formed database IDs and no NULL average. Reader tests updated.
- 2.8-2.10 `demo_reconcile2.py` CAL: the drill's entry cutoff = DAY 15:30:00 (EntryCutoff(4, DAY) = min(session end - 30 min,
  SafetyFlat 15:30)) and the separate ten-minute hold deadline from the submission line; strict parsing of every outcome-like FPX
  line (malformed, null, uncertain, other-signal, repeated names or IDs fail; at most two; each at or after the hold deadline; one
  database order per name); the entry return line = the entry order ID; every execution line names a new execution and agrees with
  the database (order, name, side, qty, price, time, commission 0); the cash line (from 50565.08, gross, modeled net = gross - 2,
  fees 0); the booked close and the commission HOLD within 60 s after the closing fill. Harness `rc107_harness.py`, `rc107_out.txt`
  (26 cases, with the real log contract).
- 2.11 `pos_close.py` (+ variants): the database is re-read right before the one press (no new execution since the first look,
  signed execution balance = both displays); tonight's residual Close is by the owner by hand, the helper only if the owner cannot
  act (runbook v8 C4); `dialog_confirm.py` stays excluded.
- 2.12 `RUNBOOK_1215_evening.md` v8: A3 not before 17:00; B2 only with the owner ready as independent operator; the abort decided
  at 18:20 with the ssh-only HOLD request and acknowledgment first; owner intervention if neither protection by 18:28.
Box receipts of today's read-only runs are included (`1215_*`). Work read-only. Do not start other agents. Do not use the network.

Do this:
1. For each R109 item 2.1-2.12: corrected, partly, or not (a table).
2. Only defects that can change tonight's outcome or certify a wrong state (install, flat tests, calibration, stopped
   reconciliation, emergency route), each with severity, file and line, scenario and the smallest fix.
3. With these tools: is the installation acceptable, are the flat-account tests acceptable, and is the first supervised
   one-micro calibration acceptable tonight, assuming the strategy review accepts the build? Answer each separately; if not,
   exactly what must change first.
End with "RESULT: TOOLS READY", "RESULT: TOOLS READY AFTER FIXES" (list them) or "RESULT: TOOLS NOT READY".
