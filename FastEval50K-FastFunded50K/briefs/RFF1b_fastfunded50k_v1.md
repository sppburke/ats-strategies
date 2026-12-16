Context for this review (please read first): this is a correctness review of the owner's own trading strategy code and its own
offline test harness. Every "payout", "account", "floor" and "reserve" below is a row or a variable in the strategy's historical
simulation (backtest accounting on recorded market data); no real account, money, firm, network or third-party system is involved,
and nothing here is run against any live system. The checks below ask whether the simulation counts a payout only when the
simulated rules say it is earned, the same defensive accounting correctness checks as in the earlier code reviews.

This is the first review of FastFunded50K, a NinjaTrader 8 strategy for a funded futures account, built from the evaluation bot
FastPass50K v33 (`FastPass50K_v33.cs` here; its notes in `base_notes/`). The owner trades the evaluation with FastPass50K and,
once it passes, the funded account; FastFunded50K is that funded bot, a separate strategy with its own state files. The funded
logic already existed inside FastPass50K (`Funded`, `FundedVersion` presets 10/5/1/0); on 15 Dec the owner chose the two-level
variant, preset 11 (preset 10 except that a trade risks 7.5% of the room while the floor is below its lock, +$100, and 10% once it
is locked), prepared as the patch `ref/apply_two_level.py` with the reference chain `ref/funded_chain_v11.csv` (3,173 trades) and
payouts `ref/funded_payouts_v11.csv` (45 payouts, $110,612.00) from `ref/funded_two.py`, the comparison `ref/compare_funded.py`,
and the analysis `ref/DECISION.md`. The implementation brief is `implementation_brief.md`; the result is `FastFunded50K.cs` with
`CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, `harness_ff1.zip`, `queue_fastfunded50k_v1.json`, the diff
`v33_to_ff1.diff`, and the offline compile against the installed NinjaTrader 8.1.9.1 assemblies (`compile_receipt.txt`,
`compile_SHA256SUMS`: check it is the hash of `FastFunded50K.cs`). The code review of v33 is `reviews/R124_code_review_v33.md`;
its section 3.3 found two inherited funded defects, and the brief asked for its HIGH guard exactly as written and the MEDIUM item
unchanged. R124 section 2 lists live corrections for the evaluation bot's successor v34; FastFunded50K v1 is not for live use until
it has absorbed them, so this review is about the funded logic, the separation from FastPass50K and the Analyzer path.

Work read-only. Do not start other agents. Do not use the network.

Do this:
1. Is every difference from v33 in `v33_to_ff1.diff` one the brief asked for (class and name, build label `FastFunded50K v1,
   module `, state paths under `Documents\NinjaTrader 8\FastFunded50K\`, funded-only preset 11 with the evaluation mode and the
   other presets unreachable, the seven edits of `ref/apply_two_level.py`, R124 3.3's HIGH guard)? Anything else, with line.
2. Does preset 11 do exactly what the reference model does (risk share 7.5% / 10% around the floor lock, every other preset 10
   parameter unchanged)? Check the reported reference comparison (`ANALYZER.md`: trades by entry time with side, micros, prices,
   exit time, strategy, account, balance; payouts by date) and reproduce it from the harness if you can.
3. Separation: can FastFunded50K and FastPass50K ever read, write, lock or switch each other's state (record, log, heartbeat,
   lock, manual switch and gate), or confuse their log lines in the evening tools? Can FastFunded50K's properties put it back into
   the evaluation mode or another preset?
4. Funded-account defects reachable in historical (Analyzer) or live operation that are specific to the funded logic: payouts,
   floor, reserve, day cap, sizing at the room boundaries, the R124 3.3 cases; severity, line, scenario and a small C# 7.3 patch.
5. Is `queue_fastfunded50k_v1.json` a correct single Analyzer job for the box (strategy FastFunded50K, only existing parameters)?
6. What must FastFunded50K absorb from v34 (R124 section 2) before any live use, and is anything in the funded logic itself a
   reason not to run the Analyzer check on the box?
End with "RESULT: READY FOR THE ANALYZER CHECK", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
