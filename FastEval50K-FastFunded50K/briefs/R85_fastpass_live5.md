This is your fifth look at the live mode of a NinjaTrader 8 strategy, FastPass50K. Your fourth review is
`R84_fourth_review.md` in your current folder (result: READY FOR DRILLS AFTER FIXES, ten items before the order-failure drills
and the funded items in its section 7). v8 was written from that review: `FastPass50K_v8.cs`, with the implementer's notes
`CHANGES.md`, `SCENARIOS.md` and `ANALYZER.md`, and the diff `v7_to_v8.diff`. It compiles against the installed NinjaTrader
8.1.9.1 assemblies (receipt in `compile_receipt.txt`). Other files: `FastPass50K_v7.cs`, `FastPass50K_v3_installed.cs` (the
version whose Analyzer back-test matches the Python twin on all 3,853 trades), `R83_third_review.md` (the drill list, its
section 6), `NOTES.md`, `README.md`, `twin.py`, `funded.py`, the demo settings and `src_ref/`. v8 also adds demo-only drill
entries (properties `DrillTimes` etc.), so that the failure drills can open trades at chosen times. Work read-only. Do not start
other agents. Do not use the network.

Do this:
1. A table of your R84 items (2.1-2.6, 3.1, 3.2, 4.1-4.6, 5.1-5.4, 6, 7.1-7.4): done, partly (what is left), or not; blocks
   the drills or not. Check the implementer's claims in CHANGES.md and SCENARIOS.md against the code; do not take them on trust.
2. New defects introduced by v8 (severity, line, scenario, a small C# 7.3 patch), especially in the exit-intention and
   exit-attempt settlement, the closing-order tracking during a normal OCO target fill, the cash confirmation with an unknown
   commission (demo connection maybe $0, paid account about $1 per round turn), the recovery marker across a restart, the state
   file format, and the drill entries' gating (they must be impossible on a non-demo account and in the Analyzer).
3. Anything reachable with BacktestChain=true that could change the 3,853-trade evaluation regression or the funded Analyzer
   results (check ANALYZER.md).
4. Your verdict for the demo drills (list which of R83's 19 drills can run on v8), and for funded qualification.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
