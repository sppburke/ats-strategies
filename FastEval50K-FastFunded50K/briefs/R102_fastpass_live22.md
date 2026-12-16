This is your twenty-second look at the live mode of a NinjaTrader 8 strategy, FastPass50K, before its installation on the test
machine (Tuesday 15 Dec, 16:00 CT). Your twenty-first review is `R101_twenty-first_review.md` in your current folder (all six R100
corrections applied correctly; the manual order-control demonstration accepted; v24 may be installed for the regressions and
flat-account tests; four corrections before the first one-micro calibration trade, sections 3.1-3.4, one more before ordinary
verified observations, section 3.5; operational safeguards in sections 7.2 and 9). v25 applies only your own C# 7.3 corrections from
R101 section 3 (3.1-3.5, with the fixture corrections), with no other change: `FastPass50K_v25.cs`, notes `CHANGES.md`,
`SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, harness `v25_harness.zip`, diff `v24_to_v25.diff`. It compiles against the installed
NinjaTrader 8.1.9.1 assemblies: `compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash
of `FastPass50K_v25.cs`).

The evening tools were corrected after your section 9 and 7.2 and are in `evening_tools/`: `RUNBOOK_1215_evening.md` (v2: install,
flat startup, handoff, stop, reconcile, release under the lock, clean empty-schedule restart, removal, calibration row, drill watch,
end state, emergency sequence after RECOVERY.md 2-6), `state_read.ps1` + `state_eval.py` (your 9.2 acceptance table, two heartbeat
samples, same run, 17-key record), `manual_on.ps1` (exact format and account), `manual_release.ps1` (your 9.3 guard: matching
heartbeat, instance lock held exclusively), `row_setup.sh` (box exit codes `[exit 0]`, STOP lines; job.sh itself always exits 0)
with `fp_1_configure_v18.py` / `fp_2_press_ok_v18.py` (exact DrillTimes / DrillAccount), `tabs_full.py` (hardened reader, 9.5),
`demo_reconcile2.py` + `reconcile.sh` (strict FLAT and CAL predicates, 9.6), `order_cancel_any.py` (general one-request cancel),
`pos_close.py` (9.7: Positions tab and Basic Entry display must agree; FLAT required after), `install_1215.sh` + `check_meta.py`
(7.2: fresh metadata, status, instrument, dates, every queued setting applied), `fp_3_enable.py`, `fp_4_disable.py`,
`fp_5_remove_old.py`, `box_ps.sh`, and the test receipts of the hardened view, the flat reconciliation (fails only on the v3 record
that step 12 moves aside) and the close-tool dry run. Other files: `FastPass50K_v24.cs`, `R100_twentieth_review.md` ...
`R83_third_review.md`, `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`,
`funded_versions.json`, `src_ref/`; the installer target is `../install_1215/target.env` (v24 until v25 is accepted). Work
read-only. Do not start other agents. Do not use the network.

Do this:
1. Check that each applied correction matches what you proposed; a table: applied correctly, partly, or not.
2. Defects in v25 that can occur in the planned calibration and ordinary one-micro observations (one entry execution, one micro,
   one protective pair, no contention), with severity, line, scenario and a small C# 7.3 patch; list multi-fill, multi-pair or
   contention cases separately as later.
3. Anything reachable with BacktestChain=true that could change the evaluation regression.
4. Is v25 acceptable to install for: the regressions, flat-account tests, the first supervised one-micro calibration trade this
   evening, and ordinary supervised one-micro observations? Answer each separately; if not, exactly what must change first.
5. With the FPX limit in place, the worst outcome on the simulated DEMO account for each remaining defect of item 2.
6. The evening tools against your sections 7.2 and 9: for each item, corrected or not; any defect in them that matters tonight,
   with the smallest fix.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
