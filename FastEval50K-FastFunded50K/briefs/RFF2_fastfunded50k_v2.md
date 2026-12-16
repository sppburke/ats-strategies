Context for this review (please read first): this is a correctness review of the owner's own trading strategy code and its own
offline test harness. Every "payout", "account", "floor" and "reserve" below is a row or a variable in the strategy's historical
simulation (backtest accounting on recorded market data); no real account, money, firm, network or third-party system is involved,
and nothing here is run against any live system.

This is the review of FastFunded50K v2, the funded-account version of the owner's NinjaTrader 8 bot. Your first review of the funded
bot is `reviews/RFF1b_review_ff1.md` (v1 faithful and ready for the Analyzer check; funded defects 4.2 and 5.2-5.7 to correct before
live use; section 7: it must absorb the evaluation bot's live corrections, many of which are gated to the one-micro drill type 4).
v2 applies the same funded transformation as v1 (funded-only, preset 11, own state folder, namespace `...Strategies.FastFunded`,
label `FastFunded50K v2`) to the current evaluation bot FastEval50K v39 (`FastEval50K_v39.cs`, notes in `base_notes/v39_*`, its
review `reviews/R135_code_review_v39.md`), and RFF1b's corrections 4.2, 5.2, 5.3, 5.4, 5.5 and 5.7 (5.6 and the inherited MEDIUM item
deliberately unchanged). The brief is `implementation_brief.md`; the result `FastFunded50K.cs` with `CHANGES.md` (including the
section on which live protections apply to ordinary funded trades), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, `harness_ff2.zip`,
`queue_fastfunded50k_v2.json`, the diffs `v39_to_ff2.diff` and `ff1_to_ff2.diff`, v1 as `FastFunded50K_v1.cs` with its notes in
`base_notes/ff1_*`, the reference model and data in `ref/`, and the offline compile against the installed NinjaTrader 8.1.9.1
assemblies (`compile_receipt.txt`, `compile_SHA256SUMS`: check it is the hash of `FastFunded50K.cs`).

Work read-only. Do not start other agents. Do not use the network.

Do this:
1. Is every difference from v39 one the brief asked for (the funded transformation as in v1, the namespace and label, RFF1b's
   corrections)? Anything else, with line. Is each RFF1b correction applied correctly, partly, or not?
2. Does preset 11 still reproduce the reference exactly (3,173 trades, 45 payouts, $110,612.00, with the four documented historical
   exceptions)? Check the reported comparison and reproduce it from the harness if you can.
3. Funded defects reachable in historical or live operation that remain or were introduced, with severity, line, scenario and a
   small C# 7.3 patch. Review the CHANGES.md analysis of which live protections cover ordinary funded trades (types 2 and 3): is
   it correct and complete, and what must change before any live funded use?
4. Is `queue_fastfunded50k_v2.json` a correct single Analyzer job? Is v2 ready for the box's Analyzer check?
End with "RESULT: READY FOR THE ANALYZER CHECK", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
