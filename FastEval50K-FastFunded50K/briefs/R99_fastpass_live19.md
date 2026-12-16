This is your nineteenth look at the live mode of a NinjaTrader 8 strategy, FastPass50K, before its installation on the test
machine (Tuesday 15 Dec, 16:00 CT). Your eighteenth review is `R98_eighteenth_review.md` in your current folder (all six R97
corrections applied correctly; the FPX limit bounds strategy-authored exits to two per reservation; v21 may be installed for the
regressions and flat-account tests; five corrections before the first one-micro calibration trade and the recommended exhaustion
notice). v22 applies only your own C# 7.3 corrections from R98 section 3 (3.1-3.5 with both parts of 3.5, and 3.6), with no other
change: `FastPass50K_v22.cs`, notes `CHANGES.md` (which snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
`RECOVERY.md`, harness `v22_harness.zip`, diff `v21_to_v22.diff`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash of `FastPass50K_v22.cs`). Other
files: `FastPass50K_v21.cs`, `R97_seventeenth_review.md` ... `R83_third_review.md`, `FastPass50K_v3_installed.cs`, `NOTES.md`,
`README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, the demo settings and `src_ref/`. Work read-only. Do
not start other agents. Do not use the network.

Do this:
1. Check that each applied correction matches what you proposed; a table: applied correctly, partly, or not.
2. Defects in v22 that can occur in the planned calibration and ordinary one-micro observations (one entry execution, one micro,
   one protective pair, no contention), with severity, line, scenario and a small C# 7.3 patch; list multi-fill, multi-pair or
   contention cases separately as later.
3. Anything reachable with BacktestChain=true that could change the evaluation regression.
4. Is v22 acceptable to install for: the regressions, flat-account tests, the first one-micro calibration trade, and ordinary
   supervised one-micro observations? Answer each separately; if not, exactly what must change first.
5. With the FPX limit in place, the worst outcome on the simulated DEMO account for each remaining defect of item 2.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
