This is your ninth look at the live mode of a NinjaTrader 8 strategy, FastPass50K. Your eighth review is `R88_eighth_review.md`
in your current folder (result: READY FOR DRILLS AFTER FIXES; seven items in its section 9, the funded items in its section 4,
and explicit conditions for R83 drills 11, 14 and 15 in its section 7). v12 was written from that review:
`FastPass50K_v12.cs`, with the implementer's notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (the operator's
recovery switch and procedure), and the diff `v11_to_v12.diff`. It compiles against the installed NinjaTrader 8.1.9.1
assemblies: `compile_receipt.txt` (its SHA256 line is the installed DLL) and `compile_SHA256SUMS` (check it is the hash of
`FastPass50K_v12.cs`). Other files: `FastPass50K_v11.cs`, `R87_seventh_review.md` ... `R83_third_review.md` (drill list),
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, the implementer's harness `v12_harness.zip`, the
demo settings and `src_ref/`. Work read-only. Do not start other agents. Do not use the network.

Do this:
1. A table of your R88 items (section 9 items 1-7; 3.1-3.6, 4.3-4.5): done, partly (what is left), or not; blocks the drills or
   not. Check the implementer's claims against the code.
2. Whether the recovery switch and RECOVERY.md meet your section 7 condition (no authored order can compete with the operator's
   own actions while the switch file exists), and any defect in them.
3. New defects introduced by v12 (severity, line, scenario, a small C# 7.3 patch).
4. Anything reachable with BacktestChain=true that could change the 3,853-trade evaluation regression or the funded Analyzer.
5. Your verdict for each of R83's 19 drills on v12 (proceed / harness only / postpone) with the exact scope on the demo account,
   and specifically for drills 11, 14 and 15 with an open one-micro drill position under supervision and the recovery switch
   available: acceptable now, with which preconditions, or exactly what still blocks each. Then funded qualification.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
