This is your twenty-fourth look at the live mode of a NinjaTrader 8 strategy, FastPass50K, before its installation on the test
machine (Tuesday 15 Dec, 16:00 CT). Your twenty-third review is `R103_twenty-third_review.md` in your current folder (all six R102
corrections applied correctly; the installer path BLOCKER cleared; v26 may be installed for the regressions and flat-account tests
after the tool fixes; strategy corrections 3.1-3.5 before the first one-micro calibration trade, 3.6 before ordinary verified
observations; tool corrections in section 7 with the BLOCKERs 7.5 and 7.9). v27 applies only your own C# 7.3 corrections from R103
section 3 (3.1-3.6), with no other change: `FastPass50K_v27.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`,
harness `v27_harness.zip`, diff `v26_to_v27.diff`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash of `FastPass50K_v27.cs`).

The evening tools were corrected after your section 7 and are in `evening_tools/`: 7.5 `state_eval.py` rewritten around the run's
own `startup <account> <contract>, run=` line in the v26 message order, with `--marked`, exact stopped-run lines, `--prev-run`
required, both samples fresh and ordered, and `state_read.ps1` printing a second box time and the whole log; 7.9
`demo_reconcile2.py` (FPX names `FPX<n>_<signal>`, database = tab on every material term for every order and execution, the CAL
identity checks you listed, cash stable over two reads); 7.8 the shared reader `tabs_lib_block.py` (embedded in four tools); 7.7
`fp_3_inspect.py` enforcing the grid (`fp_3_inspect_on.py` / `_off`), `enable_row.sh` (only the documented Order Confirmation
interruption) and `disable_row.sh`, pipeline statuses, runner start and stop; 7.4 `check_meta.py` (property grid, future times,
Calculate from the staged source, CashOnlyEntryPerMicro in both queues, unique attempt suffix); 7.3 step 9 snapshot = NEW and the
step-5 DLL; 7.10 the cancel and Close helpers; 7.11 runbook v4. Box receipts: the reader (COMPLETE), the FLAT reconciliation (only
the v3 record fails) and the Close dry run. `target.env` still selects v26. Other files: `FastPass50K_v26.cs`,
`R102_twenty-second_review.md` ... `R83_third_review.md`, `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`,
`funded.py`, `funded_select.py`, `funded_versions.json`, `src_ref/`. Work read-only. Do not start other agents. Do not use the
network.

Do this:
1. Check that each applied correction matches what you proposed; a table: applied correctly, partly, or not.
2. Defects in v27 that can occur in the planned calibration and ordinary one-micro observations (one entry execution, one micro,
   one protective pair, no contention), with severity, line, scenario and a small C# 7.3 patch; list multi-fill, multi-pair or
   contention cases separately as later.
3. Anything reachable with BacktestChain=true that could change the evaluation regression.
4. Is v27 acceptable to install for: the regressions, flat-account tests, the first supervised one-micro calibration trade this
   evening, and ordinary supervised one-micro observations? Answer each separately; if not, exactly what must change first.
5. With the FPX limit in place, the worst outcome on the simulated DEMO account for each remaining defect of item 2.
6. The evening tools against your section 7: for each item, corrected or not; only defects that can change tonight's outcome or
   certify a wrong state, each with the smallest fix.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
