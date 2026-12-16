This is your twenty-fifth look at the live mode of a NinjaTrader 8 strategy, FastPass50K, before its installation on the test
machine (Tuesday 15 Dec, 16:00 CT). Your twenty-fourth review is `R104_twenty-fourth_review.md` in your current folder (all six R103
corrections applied correctly; v27 may be installed for the regressions and flat-account tests after the tool fixes; strategy
corrections 3.1-3.6 before the first one-micro calibration trade, 3.7 before ordinary verified observations; a build-identifying
message (7.3); tool corrections in section 7 with the CAL reconciliation BLOCKER). v28 applies only your own C# 7.3 corrections from
R104 section 3 (3.1-3.7) and your 7.3 build message (identifier `FastPass50K v28`, in State.DataLoaded, and once with Note() just
before the live `startup ...` line), with no other change: `FastPass50K_v28.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`,
`RECOVERY.md`, harness `v28_harness.zip`, diff `v27_to_v28.diff`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash of `FastPass50K_v28.cs`).

The evening tools were corrected after your section 7 and are in `evening_tools/` (the 14 Dec enable receipt `03_enable_b.txt` is
included): 7.3 snapshot comparisons without asserts, `mvid.ps1` (the DLL's module version id, recorded at install step 5) and
`state_eval.py --mvid` (the run's build line must carry it); 7.4 `check_meta.py` actual contract and From/To, CashOnlyEntryPerMicro
required; 7.5 `state_eval.py` schedule/settings/status/yardstick, per-sample chronology, previous-run startup and clean parsed stop,
`--expect-recovery`, the marked signal from the run's own marker line, MANUAL ON before both samples; 7.7 `enable_row.sh` accepts
only the complete documented interruption (then exactly one acknowledged notice), `box_ps.sh` pipeline status; 7.8 the shared reader;
7.9 `demo_reconcile2.py` (accepted baseline archive term by term, every order's fills = its executions, CAL: trading-date window,
baseline contract, execution = order, entry Market, FPX Sell 1 Market and = the run's returned-order lines, target >= limit, on-tick,
second view + database re-read, a separate POSTING CONSISTENT / UNVERIFIED line using the entry cash recorded at B4); 7.10 the cancel
keeps the initial terminal state, the Close never confirms by itself (`CONFIRMATION PENDING`) and `dialog_confirm.py` presses only on
an exact title/text/button; 7.11 runbook v5. Receipts: reader COMPLETE, FLAT reconciliation (75 checks; only the v3 record fails),
Close dry run. `target.env` still selects v27. Other files: `FastPass50K_v27.cs`, `R103_twenty-third_review.md` ...
`R83_third_review.md`, `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`,
`funded_versions.json`, `src_ref/`. Work read-only. Do not start other agents. Do not use the network.

Do this:
1. Check that each applied correction and the build message match what you proposed; a table: applied correctly, partly, or not.
2. Defects in v28 that can occur in the planned calibration and ordinary one-micro observations (one entry execution, one micro,
   one protective pair, no contention), with severity, line, scenario and a small C# 7.3 patch; list multi-fill, multi-pair or
   contention cases separately as later.
3. Anything reachable with BacktestChain=true that could change the evaluation regression.
4. Is v28 acceptable to install for: the regressions, flat-account tests, the first supervised one-micro calibration trade this
   evening, and ordinary supervised one-micro observations? Answer each separately; if not, exactly what must change first.
5. With the FPX limit in place, the worst outcome on the simulated DEMO account for each remaining defect of item 2.
6. The evening tools against your section 7: for each item, corrected or not; only defects that can change tonight's outcome or
   certify a wrong state, each with the smallest fix.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
