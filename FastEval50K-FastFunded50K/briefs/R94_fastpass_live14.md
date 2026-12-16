This is your fourteenth look at the live mode of a NinjaTrader 8 strategy, FastPass50K, before its installation on the test
machine (Tuesday 15 Dec, 16:00 CT). Your thirteenth review is `R93_thirteenth_review.md` in your current folder: v16 may be
installed for the regressions and flat-account tests; its section 7 lists seven narrow live corrections before the first
one-micro calibration trade. v17 was written from those seven items only: `FastPass50K_v17.cs`, with the implementer's notes
`CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, the harness `v17_harness.zip`, and the diff `v16_to_v17.diff`. It
compiles against the installed NinjaTrader 8.1.9.1 assemblies: `compile_receipt.txt` (SHA256 line = installed DLL) and
`compile_SHA256SUMS` (check it is the hash of `FastPass50K_v17.cs`). Other files: `FastPass50K_v16.cs`, `R92_twelfth_review.md`
... `R83_third_review.md`, `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`,
`funded_versions.json`, the demo settings and `src_ref/`. Work read-only. Do not start other agents. Do not use the network.

New evidence from the DEMO account (read-only, 15 Dec 03:38 CT), important for the calibration design: the old v3 bot's
nine-micro entry (three fills) shows Commission $0.00 and Fee $0.00 on every execution, in the Executions tab and in NinjaTrader's
database; yet the Accounts tab's Cash value is $49,991.54, while v3 recorded the starting cash as exactly 50,000.00 at 20:08 and
no position has closed since (Gross realized PnL $0.00). So about $8.46 (about $0.94 per micro) was posted to cash at the entry
without appearing in any execution record. The exit side and final cash will be recorded this morning.

Do this:
1. A table of your R93 section 7 items 1-7: done, partly (what is left), or not.
2. New defects introduced by v17 that matter for the planned steps (severity, line, scenario, a small C# 7.3 patch); list the
   rest as later.
3. How v17's cash confirmation and VerifiedRoundTurn check behave with fees that are posted to cash but absent from the
   execution records (as on this DEMO connection), for the calibration trade and for ordinary trades afterwards; if that design
   cannot work on this connection, the smallest correct change.
4. Anything reachable with BacktestChain=true that could change the evaluation regression.
5. Is v17 acceptable to install for: the regressions, flat-account tests, the first one-micro calibration trade, and ordinary
   supervised one-micro observations? Answer each separately; if not, exactly what must change first.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
