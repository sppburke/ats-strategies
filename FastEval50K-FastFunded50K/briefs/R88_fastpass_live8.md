This is your eighth look at the live mode of a NinjaTrader 8 strategy, FastPass50K. Your seventh review is
`R87_seventh_review.md` in your current folder (result: READY FOR DRILLS AFTER FIXES; seven items before the exposed
order-failure drills, the funded items in its section 4). v11 was written from that review: `FastPass50K_v11.cs`, with the
implementer's notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, and the diff `v10_to_v11.diff`. It compiles against the
installed NinjaTrader 8.1.9.1 assemblies: `compile_receipt.txt` (its SHA256 line is the installed DLL) and
`compile_SHA256SUMS` (the hash of the exact source compiled; check it is `FastPass50K_v11.cs`). New in v11 besides the fixes: live
trading refuses to start when drills are configured unless MaxMicros is 1, DrillOnly is on, Funded is off and DrillSide is
explicit; TraceOrders is on in live mode; `FundedDataExceptions` lets a diagnostic funded run settle the documented data-gap
dates only when flat with nothing outstanding. The operator will configure the demo row separately (the install step no
longer re-enables the old row) and calibrate the fees with the first one-micro trade. Other files: `FastPass50K_v10.cs`,
`R86_sixth_review.md`, `R85_fifth_review.md`, `R84_fourth_review.md`, `R83_third_review.md` (drill list),
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, the demo
settings and `src_ref/`. Work read-only. Do not start other agents. Do not use the network.

Do this:
1. A table of your R87 items (section 6 items 1-7; 3.1-3.8, 4.2-4.5): done, partly (what is left), or not; blocks the drills or
   not. Check the implementer's claims against the code.
2. New defects introduced by v11 (severity, line, scenario, a small C# 7.3 patch).
3. Anything reachable with BacktestChain=true that could change the 3,853-trade evaluation regression or the funded Analyzer.
4. Your verdict for each of R83's 19 drills on v11 (proceed / harness only / postpone), with the exact scope on the demo
   account, and for funded qualification. For R83 drills 11, 14 and 15 with an open one-micro drill position on the demo
   account under supervision, say whether each is now acceptable and with what preconditions, or exactly what still blocks it.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
