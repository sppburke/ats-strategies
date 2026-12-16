This is your thirtieth look at the live mode of a NinjaTrader 8 strategy, FastPass50K. Your twenty-ninth review is
`R122_twenty-ninth_review.md` in your current folder (all five R111 corrections applied correctly; v32 preferred to v31 and approved
for the evaluation regressions and supervised flat-account tests with an empty drill schedule; the first one-micro calibration
withheld until §§2.4-2.7 and §§3.1-3.7 are corrected, ordinary one-micro observations until §3.8 too; a unique identifier
`FastPass50K v33` for the successor). v33 applies only your own C# 7.3 corrections from R122 §2.7 (the cumulative startup
correction) and §§3.1-3.8 and changes the build identifier to `FastPass50K v33`, with no other change; the implementation brief is
`implementation_brief.md`. Files: `FastPass50K_v33.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`,
harness `v33_harness.zip`, diff `v32_to_v33.diff`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash of `FastPass50K_v33.cs`). Other
files: `FastPass50K_v32.cs`, your earlier reviews `R111_...` back to `R83_...`, `FastPass50K_v3_installed.cs`, `NOTES.md`,
`README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, the funded v10 reference and `compare_funded.py`,
`src_ref/`, the two row templates `rehearsal_settings_fp_*_v18.py`, the two DEMO account receipts, and `evidence_1215/` (the two
15 Dec live starts and the evening tools' exact log grammar).

Context: Wednesday 16 Dec, 16:00 CT, the newest approved build is installed on the test machine; the flat-account tests follow
after 17:00 on the simulated DEMO account, and the one-micro calibration (18:30 bar, long, one micro, stop 40 / target 80 ticks,
hold 10 minutes, DrillOnly, VerifiedRoundTurn -1, CashOnlyEntryPerMicro -1, CostPerMicro 2) runs that evening only if the flat
tests pass and the strategy code is approved for it.

This review covers the strategy code only (the tools are reviewed separately). Work read-only. Do not start other agents. Do not
use the network.

Do this:
1. Check that each applied correction (§2.7 all parts, §§3.1-3.8) and the v33 identifier match what you proposed; a table: applied
   correctly, partly, or not. Confirm that no existing log message changed, and that every new text keeps the tools' grammar
   (`evidence_1215/log_grammar.py`: no event keyword, no trade form, no second time stamp).
2. Defects in v33 that can occur in the flat-account tests, the planned calibration and ordinary one-micro observations, with
   severity, line, scenario and a small C# 7.3 patch; multi-fill, multi-pair or contention cases separately as later.
   Distinguish defects that need inconsistent provider evidence from ones reachable with ordinary Simulation-connection callbacks.
3. Anything reachable with BacktestChain=true that could change the evaluation regression or the funded v10 chain.
4. For the strategy code alone, is v33 acceptable to install for: the regressions, the flat-account tests, the first supervised
   one-micro calibration trade, and ordinary supervised one-micro observations? Answer each separately; if not, exactly what must
   change first. Say whether v33 is preferable to v32 for Wednesday's installation.
5. With the FPX limit in place, the worst outcome on the simulated DEMO account for each remaining defect of item 2.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
