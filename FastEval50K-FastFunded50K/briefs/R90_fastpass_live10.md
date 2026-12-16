This is your tenth look at the live mode of a NinjaTrader 8 strategy, FastPass50K, and the last review before it is installed
on the test machine (Tuesday 15 Dec, 16:00 CT). Your ninth review is `R89_ninth_review.md` in your current folder (result:
READY FOR DRILLS AFTER FIXES; seven items in its section 10). v13 was written from that review: `FastPass50K_v13.cs`, with the
implementer's notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, the updated `RECOVERY.md`, the extended harness
`v13_harness.zip`, and the diff `v12_to_v13.diff`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash of `FastPass50K_v13.cs`).
Other files: `FastPass50K_v12.cs`, `R88_eighth_review.md` ... `R83_third_review.md` (drill list), `FastPass50K_v3_installed.cs`,
`NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, the demo settings and `src_ref/`. Work
read-only. Do not start other agents. Do not use the network.

The plan after installation: the NinjaTrader evaluation regression (3,853 trades, also with extreme drill settings), the
dedicated DEMO configuration of your section 7 (one micro, DrillOnly, explicit side, one drill time, fees unknown), one
calibration trade, ordinary one-micro observations, flat-account drills, and a demonstration of the operator recovery route
on the DEMO account. The logs of those steps will be given to you before any exposed drill.

Do this:
1. A table of your R89 items (section 10 items 1-7; 3.2-3.5, 4.1-4.6, 5.3-5.5): done, partly (what is left), or not; blocks
   what. Check the implementer's claims against the code.
2. New defects introduced by v13 (severity, line, scenario, a small C# 7.3 patch).
3. Anything reachable with BacktestChain=true that could change the evaluation regression or the funded Analyzer.
4. Is v13 acceptable to install for the plan above? If not, exactly what must change first.
5. For R83 drills 11, 14 and 15 with an open one-micro drill position under supervision: what evidence from the installed
   steps above you will need to see, and which code items (if any) still block them.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
